# Method: RepoNav

RepoNav is not a new retriever. It is a post-retrieval interface layer built on top of dense chunk retrieval.

The method changes how evidence is presented to the agent:

- `[ANCHORS]`: query-matched entry points inside candidate files.
- `[GLIMPSE]`: compact file-internal structure that exposes non-anchor symbols.
- `[CANDIDATE_TARGETS]`: a short list of likely implementation targets derived from anchors, lightweight same-file context, and structural sketch entries.
- `list_symbols`: a read-only skeleton tool for inspecting candidate files without dumping full code bodies.

The released RepoNav setting uses the paper configuration: hybrid file scoring
with `alpha=0.5`, structural parsing for the top five candidate files, and
full initial scaffold expansion for the top three.

Compared with Snippet Search, RepoNav makes the unit of attention closer to files and symbols rather than isolated text fragments. This helps the agent compare sibling functions, recover from misleading local matches, and perform targeted verification before final localization.
