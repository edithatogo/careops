# Flow diagrams

The source copy contains the [reviewed grants registry import diagram](generated/source-grants-registry-reviewed-import.svg).

For a separately authorised native catalogue append, the selected private
profile must provide `documentationTarget.reviewedAppends[scope]` with the
exact `pageId`, `controlId`, and `controlSha256`. The digest is SHA-256 over the
UTF-8 bytes of `JSON.stringify` of the complete new control. Review that control
before pinning it; the pin itself does not authorise publication. Existing native
page ownership and readback requirements continue to apply.
Other diagrams listed in earlier indexes are absent from this source copy. Consult
their native owners for any private component inventories and deployment evidence.
A diagram describes a source design; it does not establish native deployment,
permissions, current configuration or operational acceptance.
