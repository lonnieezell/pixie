import SwiftUI

/// The right-hand panel that shows metadata for the selected binder item.
struct InspectorView: View {
    @ObservedObject var item: BinderItem
    @State private var tab: InspectorTab = .synopsis

    var body: some View {
        VStack(alignment: .leading) {
            Picker("Inspector", selection: $tab) {
                Text("Synopsis").tag(InspectorTab.synopsis)
                Text("Notes").tag(InspectorTab.notes)
                Text("Snapshots").tag(InspectorTab.snapshots)
                Text("Comments").tag(InspectorTab.comments)
            }
            .pickerStyle(.segmented)

            switch tab {
            case .synopsis:
                TextEditor(text: $item.synopsis)
                Picker("Label", selection: $item.label) {
                    ForEach(ItemLabel.allCases) { Text($0.name).tag($0) }
                }
                Picker("Status", selection: $item.status) {
                    Text("To Do").tag(Status.todo)
                    Text("First Draft").tag(Status.firstDraft)
                    Text("Revised Draft").tag(Status.revised)
                    Text("Done").tag(Status.done)
                }
                Toggle("Include in Export", isOn: $item.includeInExport)
                Stepper("Word Target: \(item.wordTarget)", value: $item.wordTarget, step: 250)
            case .notes:
                TextEditor(text: $item.notes)
            case .snapshots:
                SnapshotsList(item: item)
            case .comments:
                CommentsList(item: item)
            }
        }
        .navigationTitle("Inspector")
    }
}

struct SnapshotsList: View {
    @ObservedObject var item: BinderItem
    @State private var confirmRollback: Snapshot?

    var body: some View {
        List(item.snapshots) { snap in
            HStack {
                Text(snap.title)
                Spacer()
                Text(snap.date, style: .date)
            }
        }
        .toolbar {
            Button("Take Snapshot") { item.takeSnapshot() }
                .help("Save a copy of this scene as it is now")
            Button("Compare") { item.compareWithCurrent() }
            Button("Roll Back") { confirmRollback = item.selectedSnapshot }
        }
        .alert("Roll back to this snapshot?", isPresented: .constant(confirmRollback != nil)) {
            Button("Roll Back", role: .destructive) { item.rollBack(to: confirmRollback!) }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("Inkwell takes a snapshot of the current text first, so you can return to it.")
        }
    }
}

struct CommentsList: View {
    @ObservedObject var item: BinderItem
    var body: some View {
        List(item.comments) { c in Text(c.body) }
            .toolbar { Button("Add Comment") { item.addComment() } }
    }
}
