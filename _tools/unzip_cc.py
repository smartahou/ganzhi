import os
import zipfile

with zipfile.ZipFile('_tools/ChineseCalendar.zip') as z:
    z.extractall('_tools')
base = '_tools/ChineseCalendar-main'
for root, dirs, files in os.walk(base):
    rel = os.path.relpath(root, base)
    print('[' + rel + ']')
    for f in files:
        print('   ', f, os.path.getsize(os.path.join(root, f)))
