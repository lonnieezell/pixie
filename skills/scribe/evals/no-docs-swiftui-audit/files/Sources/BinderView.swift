import SwiftUI

/// The left-hand outline of a project: parts, chapters and scenes.
struct BinderView: View {
    @EnvironmentObject var project: Project
    @State private var showingEmptyTrashConfirm = false

    var body: some View {
        List(selection: $project.selection) {
            Section("Manuscript") {
                OutlineGroup(project.manuscript, children: \.children) { item in
                    Label(item.title, systemImage: item.isFolder ? "folder" : "doc.text")
                }
            }
            Section("Research") {
                OutlineGroup(project.research, children: \.children) { item in
                    Label(item.title, systemImage: "paperclip")
                }
            }
            Section("Trash") {
                ForEach(project.trash) { item in
                    Label(item.title, systemImage: "trash")
                }
            }
        }
        .navigationTitle("Binder")
        .toolbar {
            Menu("Add") {
                Button("New Scene") { project.addScene() }
                Button("New Chapter") { project.addChapter() }
                Button("New Part") { project.addPart() }
            }
            .help("Add a scene, chapter or part below the selected item")
        }
        .contextMenu(forSelectionType: BinderItem.ID.self) { ids in
            Button("Split at Cursor") { project.split(ids) }
            Button("Merge Scenes") { project.merge(ids) }
            Button("Save Version") { project.takeSnapshot(of: ids) }
            Button("Move to Trash", role: .destructive) { project.moveToTrash(ids) }
            Button("Restore from Trash") { project.restore(ids) }
        }
        .confirmationDialog("Empty Trash?", isPresented: $showingEmptyTrashConfirm) {
            Button("Empty Trash", role: .destructive) { project.emptyTrash() }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("Items in the Trash will be deleted permanently. You can't undo this.")
        }
    }
}
