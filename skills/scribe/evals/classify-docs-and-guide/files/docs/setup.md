# Development setup

1. Install Xcode 16 and run `xcode-select --install`.
2. Install dependencies: `brew bundle` then `swift package resolve`.
3. Open `Inkwell.xcodeproj` and set your team under Signing & Capabilities.
4. Add the iCloud container `iCloud.com.example.inkwell` to your provisioning profile.
5. Run the `Inkwell` scheme. To run tests, use `xcodebuild test -scheme Inkwell`.

## Releasing

Bump `MARKETING_VERSION`, tag `vX.Y.Z`, and open a PR against `main`. CI notarizes and uploads the build.
