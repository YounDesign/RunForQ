# Ajoute les permissions GPS / écran allumé au manifeste Android généré par Capacitor
import re
p = 'android/app/src/main/AndroidManifest.xml'
s = open(p, encoding='utf-8').read()
perms = [
 'android.permission.INTERNET',
 'android.permission.ACCESS_FINE_LOCATION',
 'android.permission.ACCESS_COARSE_LOCATION',
 'android.permission.WAKE_LOCK',
 'android.permission.VIBRATE',
]
add = ''
for q in perms:
    if q not in s:
        add += f'    <uses-permission android:name="{q}" />\n'
add += '    <uses-feature android:name="android.hardware.location.gps" android:required="false" />\n'
s = s.replace('</manifest>', add + '</manifest>')
open(p, 'w', encoding='utf-8').write(s)
print('Manifeste patché')
