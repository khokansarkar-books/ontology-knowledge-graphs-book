# Chapter 21 — Performance and scale — listing from Section 21.6, as printed in the book.
changed = subjects_touched_by_this_load()        # from the load log or a diff
ok, report, _ = validate(g, shacl_graph=shapes,
                         focus_nodes=changed, inplace=True)
