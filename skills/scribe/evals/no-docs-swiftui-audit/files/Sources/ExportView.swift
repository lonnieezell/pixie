import SwiftUI

/// Compiles the manuscript (every binder item with "Include in Export" on)
/// into a single file.
struct ExportView: View {
    @EnvironmentObject var project: Project
    @State private var format: ExportFormat = .epub
    @State private var includeFrontMatter = true
    @State private var includeComments = false
    @State private var sceneSeparator = "#"

    var body: some View {
        Form {
            Picker("Format", selection: $format) {
                Text("EPUB").tag(ExportFormat.epub)
                Text("Word (.docx)").tag(ExportFormat.docx)
                Text("PDF").tag(ExportFormat.pdf)
                Text("Markdown").tag(ExportFormat.markdown)
            }
            if format == .markdown {
                Toggle("Add Front Matter", isOn: $includeFrontMatter)
                    .help("Adds a block of title, author and date at the top of each file, for tools like Pandoc and static site generators")
            }
            Toggle("Include Comments", isOn: $includeComments)
            TextField("Scene Separator", text: $sceneSeparator)
            Section("Metadata") {
                TextField("Title", text: $project.title)
                TextField("Author", text: $project.author)
            }
        }
        .toolbar {
            Button("Export…") { project.export(format: format) }
                .keyboardShortcut("e", modifiers: [.command, .shift])
        }
        .navigationTitle("Export Manuscript")
    }
}

enum ExportError: LocalizedError {
    case nothingIncluded, coverTooLarge

    var errorDescription: String? {
        switch self {
        case .nothingIncluded: return "Nothing to export. Turn on Include in Export for at least one scene."
        case .coverTooLarge: return "The cover image is larger than 5 MB. Choose a smaller image."
        }
    }
}
