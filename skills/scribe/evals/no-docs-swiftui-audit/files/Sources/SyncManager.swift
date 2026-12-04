import Foundation
import SwiftUI

/// Syncs projects through iCloud Drive. When the same scene was edited on two
/// devices before either synced, both versions are kept and the user picks.
final class SyncManager: ObservableObject {
    @Published var conflicts: [SyncConflict] = []
    @Published var status: SyncStatus = .idle

    enum SyncError: LocalizedError {
        case offline, quotaExceeded, projectOpenElsewhere

        var errorDescription: String? {
            switch self {
            case .offline: return "Can't sync right now. Inkwell will try again when you're online."
            case .quotaExceeded: return "Your iCloud storage is full. Inkwell can't upload changes until you free up space."
            case .projectOpenElsewhere: return "This project is open on another device. Close it there before syncing."
            }
        }
    }

    /// Keeps both copies: the other device's version is saved next to the
    /// original as "<Scene> (Conflicted Copy from <Device>)".
    func resolve(_ conflict: SyncConflict, keeping choice: ConflictChoice) {
        switch choice {
        case .keepThisDevice: conflict.discardOther()
        case .keepOtherDevice: conflict.replaceLocal()
        case .keepBoth: conflict.keepBoth()
        }
    }
}

struct SyncConflictSheet: View {
    let conflict: SyncConflict
    @EnvironmentObject var sync: SyncManager

    var body: some View {
        VStack(spacing: 16) {
            Text("Sync Conflict")
                .font(.title2)
            Text("\"\(conflict.sceneTitle)\" was changed on this Mac and on \(conflict.otherDevice) before they could sync.")
            HStack {
                Button("Keep This Mac's Version") { sync.resolve(conflict, keeping: .keepThisDevice) }
                Button("Keep \(conflict.otherDevice)'s Version") { sync.resolve(conflict, keeping: .keepOtherDevice) }
                Button("Keep Both") { sync.resolve(conflict, keeping: .keepBoth) }
                    .keyboardShortcut(.defaultAction)
            }
            Text("Keep Both saves the other version as a conflicted copy next to the original scene.")
                .font(.footnote)
        }
        .padding()
    }
}

struct SyncSettingsView: View {
    @AppStorage("syncEnabled") var syncEnabled = true
    @AppStorage("syncOnCellular") var syncOnCellular = false
    @AppStorage("backupCount") var backupCount = 5

    var body: some View {
        Form {
            Section("Sync") {
                Toggle("Sync Projects with iCloud", isOn: $syncEnabled)
                Toggle("Use Cellular Data", isOn: $syncOnCellular)
            }
            Section("Backups") {
                Stepper("Keep \(backupCount) Backups", value: $backupCount, in: 1...25)
                Button("Back Up Now") { BackupManager.shared.backUpNow() }
                Button("Show Backups in Finder") { BackupManager.shared.reveal() }
            }
        }
        .navigationTitle("Sync & Backup")
    }
}
