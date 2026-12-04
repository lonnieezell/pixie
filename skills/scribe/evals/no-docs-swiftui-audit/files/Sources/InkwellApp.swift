import SwiftUI

@main
struct InkwellApp: App {
    @StateObject var sync = SyncManager()

    var body: some Scene {
        DocumentGroup(newDocument: Project()) { file in
            ContentView()
                .environmentObject(file.document)
                .environmentObject(sync)
        }
        .commands {
            CommandMenu("Project") {
                Button("Export Manuscript…") { ExportCommand.run() }
                Button("Take Snapshot") { SnapshotCommand.run() }
                    .keyboardShortcut("5", modifiers: .command)
                Button("Show Word Count") { WordCount.show() }
            }
            CommandMenu("Writing") {
                Button("Focus Mode") { FocusMode.toggle() }
                    .keyboardShortcut("f", modifiers: [.command, .option])
                Button("Set Session Target…") { SessionTarget.edit() }
            }
        }
        Settings {
            TabView {
                GeneralSettingsView()
                    .tabItem { Label("General", systemImage: "gear") }
                SyncSettingsView()
                    .tabItem { Label("Sync & Backup", systemImage: "icloud") }
            }
        }
    }
}

struct GeneralSettingsView: View {
    @AppStorage("autosaveSeconds") var autosave = 2
    @AppStorage("typewriterScrolling") var typewriter = false
    var body: some View {
        Form {
            Picker("Save Changes", selection: $autosave) {
                Text("After 2 Seconds").tag(2)
                Text("After 10 Seconds").tag(10)
            }
            Toggle("Typewriter Scrolling", isOn: $typewriter)
        }
    }
}
