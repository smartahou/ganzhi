import hashlib
import os
import shutil
import time

os.makedirs('backups', exist_ok=True)
ts = time.strftime('%Y%m%d_%H%M%S')
dst = 'backups/events.sample.%s.json' % ts
shutil.copy2('events.sample.json', dst)
h = hashlib.sha256(open(dst, 'rb').read()).hexdigest().upper()
print('backup:', dst)
print('sha256:', h)
