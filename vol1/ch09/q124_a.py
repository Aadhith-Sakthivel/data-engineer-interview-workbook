import copy

template = {"status": "NEW", "tags": []}
alias = template                  # same object
shallow = dict(template)          # new dict, shared list
deep = copy.deepcopy(template)    # nothing shared

shallow["status"] = "SHIPPED"
shallow["tags"].append("priority")

print(template)
print(alias is template, shallow["tags"] is template["tags"])
print(deep)

grid = [[0] * 3] * 2              # two references to ONE row
grid[0][0] = 1
print(grid)
safe = [[0] * 3 for _ in range(2)]
safe[0][0] = 1
print(safe)
