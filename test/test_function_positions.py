"""Mutate one function at a time, retaining the original words."""
import cgel


def warnings(body):
    tree, = cgel.parse(body)
    tree.text = tree.node_yield(tree.get_root())
    tree.metadata = {"sent_id": "example", "text": tree.text, "sent": tree.sentence(gaps=True)}
    tree.draw()
    previous = cgel.nWarn
    try:
        return tree.validate() - previous
    finally:
        cgel.nWarn = previous


def test_determiner_cannot_replace_subject():
    source = '(Clause :Subj (NP :Head (Nom :Head (N :t "Kim"))) :Head (VP :Head (V :t "left" :l "leave" :xpos "VBD")))'
    assert warnings(source) == 0
    assert warnings(source.replace(':Subj', ':Det')) > 0


def test_extraposed_object_requires_outer_layer():
    source = ('(Clause :Subj (NP :Head (Nom :Head (N :t "Kim"))) '
              ':Head (VP :Head (V :t "knew" :l "know" :xpos "VBD") '
              ':Comp (Clause :Subj (NP :Head (Nom :Head (N :t "Pat"))) '
              ':Head (VP :Head (V :t "left" :l "leave" :xpos "VBD")))))')
    assert warnings(source) == 0
    assert warnings(source.replace(':Comp', ':ExtraposedObj')) > 0
