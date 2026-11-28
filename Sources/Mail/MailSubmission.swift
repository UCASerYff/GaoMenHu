import Foundation

/// Only irreversible-attempt metadata lives here. Body, recipients, attachment
/// bytes and credentials remain in their original Library/cache/Keychain stores.
enum MailSubmissionPhase: String, Codable, Hashable {
    case unverified, pending, accepted, completed

    var order: Int {
        switch self {
        case .unverified: return -1
        case .pending: return 0
        case .accepted: return 1
        case .completed: return 2
        }
    }
}
struct MailSubmissionState: Equatable {
    let draftID: UUID
    let phase: MailSubmissionPhase
    let acceptedAt: Date?
    let warning: String?
}
enum MailSubmissionLocalStep: Equatable { case cache, library }
struct MailSubmissionRecord: Codable, Equatable {
    var draftID: UUID
    var accountID: UUID
    var draftDigest: String
    var receiptDigest: String
    var phase: MailSubmissionPhase = .pending
    var attemptedAt: Date
    var acceptedAt: Date?
    var sentCopyFailed = false
    var receiptID: String { accountID.uuidString + "|local|" + draftID.uuidString }
    var state: MailSubmissionState {
        MailSubmissionState(draftID: draftID, phase: phase, acceptedAt: acceptedAt,
            warning: sentCopyFailed ? "服务商已接受邮件，但其已发送文件夹副本保存失败；请核对服务商，切勿重发。" : nil)
    }
    static func digest(of draft: MailDraft) throws -> String {
        var canonical = draft; canonical.updatedAt = .distantPast
        return MailStorage.digest(try MailStorage.encoder.encode(canonical))
    }
    static func digest(of receipt: CachedMessage) throws -> String { MailStorage.digest(try MailStorage.encoder.encode(receipt)) }
    func matchesDraft(_ value: MailDraft) throws -> Bool {
        guard value.id == draftID, value.accountID == accountID else { return false }
        return try Self.digest(of: value) == draftDigest
    }
    func matchesReceipt(_ value: CachedMessage) throws -> Bool {
        guard value.id == receiptID, value.accountID == accountID else { return false }
        return try Self.digest(of: value) == receiptDigest
    }

    func sharesAttempt(with other: MailSubmissionRecord) -> Bool {
        draftID == other.draftID && accountID == other.accountID && draftDigest == other.draftDigest &&
            receiptDigest == other.receiptDigest && attemptedAt == other.attemptedAt
    }

    func agreesAboutAcceptance(with other: MailSubmissionRecord) -> Bool {
        phase == .pending || other.phase == .pending ||
            (acceptedAt == other.acceptedAt && sentCopyFailed == other.sentCopyFailed)
    }
}
struct MailSubmissionLedger: Codable {
    var schemaVersion = 1
    var records: [MailSubmissionRecord] = []
    // Older stores omit this field. A quarantined draft never implies an SMTP attempt.
    var unverifiedDraftIDs: [UUID]?
    static let maximumBytes = 16 * 1024 * 1024
    var unverifiedDrafts: Set<UUID> { Set(unverifiedDraftIDs ?? []) }
    mutating func quarantine(_ ids: Set<UUID>) {
        let combined = unverifiedDrafts.union(ids)
        if !combined.isEmpty { unverifiedDraftIDs = combined.sorted { $0.uuidString < $1.uuidString } }
    }
    static func decode(_ bytes: Data) throws -> MailSubmissionLedger {
        guard bytes.count <= maximumBytes else { throw MailAppError.message("本机发送事务超过安全读取预算，未发送邮件。") }
        let ledger = try MailStorage.decoder.decode(Self.self, from: bytes)
        guard ledger.schemaVersion == 1, ledger.records.count <= 10_000,
              Set(ledger.records.map(\.draftID)).count == ledger.records.count,
              ledger.unverifiedDrafts.count <= 10_000,
              ledger.unverifiedDrafts.count == (ledger.unverifiedDraftIDs?.count ?? 0) else {
            throw MailAppError.message("本机发送事务版本、数量或标识无效，已阻止重复发送。")
        }
        func validDigest(_ value: String) -> Bool { value.count == 64 && value.utf8.allSatisfy { (48...57).contains($0) || (97...102).contains($0) } }
        for record in ledger.records {
            guard validDigest(record.draftDigest), validDigest(record.receiptDigest),
                  record.phase != .unverified, (record.phase == .pending) == (record.acceptedAt == nil),
                  record.phase != .pending || !record.sentCopyFailed else {
                throw MailAppError.message("本机发送事务摘要或阶段无效，已阻止重复发送。")
            }
        }
        return ledger
    }
}

struct MailBackup {
    private struct Contents: Codable {
        let library: MailLibrary
        let submissions: MailSubmissionLedger
    }
    private struct Envelope: Codable {
        var format = "GaoMenHu.MailBackup"
        var schemaVersion = 2
        let payload: Data
        let sha256: String
    }

    static let maximumBytes = 112 * 1024 * 1024
    let library: MailLibrary
    let submissions: MailSubmissionLedger
    let isLegacy: Bool

    static func encode(library: MailLibrary, submissions: MailSubmissionLedger) throws -> Data {
        try MailValidation.validate(library)
        _ = try MailSubmissionLedger.decode(MailStorage.encoder.encode(submissions))
        let payload = try MailStorage.encoder.encode(Contents(library: library, submissions: submissions))
        let bytes = try MailStorage.encoder.encode(Envelope(payload: payload, sha256: MailStorage.digest(payload)))
        guard bytes.count <= maximumBytes else { throw invalid() }
        return bytes
    }

    static func decode(_ bytes: Data) throws -> MailBackup {
        guard !bytes.isEmpty, bytes.count <= maximumBytes,
              let fields = try JSONSerialization.jsonObject(with: bytes) as? [String: Any] else { throw invalid() }
        if fields["format"] != nil || fields["payload"] != nil || fields["sha256"] != nil {
            guard Set(fields.keys) == ["format", "schemaVersion", "payload", "sha256"] else { throw invalid() }
            let envelope = try MailStorage.decoder.decode(Envelope.self, from: bytes)
            guard envelope.format == "GaoMenHu.MailBackup", envelope.schemaVersion == 2,
                  MailStorage.digest(envelope.payload) == envelope.sha256,
                  let payloadFields = try JSONSerialization.jsonObject(with: envelope.payload) as? [String: Any],
                  Set(payloadFields.keys) == ["library", "submissions"] else { throw invalid() }
            let contents = try MailStorage.decoder.decode(Contents.self, from: envelope.payload)
            try MailValidation.validate(contents.library)
            let ledger = try MailSubmissionLedger.decode(MailStorage.encoder.encode(contents.submissions))
            return MailBackup(library: contents.library, submissions: ledger, isLegacy: false)
        }
        guard Set(fields.keys) == ["schemaVersion", "identities", "accounts", "platforms", "drafts", "preferences"] else {
            throw invalid()
        }
        let library = try MailStorage.decoder.decode(MailLibrary.self, from: bytes)
        try MailValidation.validate(library)
        return MailBackup(library: library, submissions: MailSubmissionLedger(), isLegacy: true)
    }

    private static func invalid() -> MailAppError {
        .message("邮件备份格式、大小或校验摘要无效，未恢复任何资料。")
    }
}
