def add_tag_bad(tag, tags=[]):
    tags.append(tag)
    return tags

print(add_tag_bad("a"))
print(add_tag_bad("b"))                 # same list as before
print(add_tag_bad.__defaults__)

def add_tag(tag, tags=None):
    if tags is None:
        tags = []                       # new list per call
    tags.append(tag)
    return tags

print(add_tag("a"), add_tag("b"))
mine = ["x"]
print(add_tag("y", mine), mine)   # caller's list changed
