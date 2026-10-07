import csv, io

text = (
    "id,status,note,status\n"          # duplicate header
    "1,NEW,,SHIPPED\n"                 # empty note
    "2,NEW\n"                          # too few fields
    "3,NEW,x,y,EXTRA\n"                # too many fields
)
reader = csv.DictReader(io.StringIO(text), restkey="_extra")
print(reader.fieldnames)
for row in reader:
    print(reader.line_num, row)

print(len(set(reader.fieldnames)) == len(reader.fieldnames))
