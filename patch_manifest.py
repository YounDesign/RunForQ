# Adapte le projet Android généré par Capacitor : permissions GPS + service d'arrière-plan
import glob, re

# 1) Permissions
p = 'android/app/src/main/AndroidManifest.xml'
s = open(p, encoding='utf-8').read()
perms = [
 'android.permission.INTERNET',
 'android.permission.ACCESS_FINE_LOCATION',
 'android.permission.ACCESS_COARSE_LOCATION',
 'android.permission.FOREGROUND_SERVICE',
 'android.permission.FOREGROUND_SERVICE_LOCATION',
 'android.permission.POST_NOTIFICATIONS',
 'android.permission.WAKE_LOCK',
 'android.permission.VIBRATE',
 'android.permission.BLUETOOTH_SCAN',
 'android.permission.BLUETOOTH_CONNECT',
]
add = ''
for q in perms:
    if q not in s:
        add += f'    <uses-permission android:name="{q}" />\n'
# Stockage partagé pour les anciennes versions d'Android (Documents/Fractionne)
# NB : BLUETOOTH et BLUETOOTH_ADMIN sont déjà déclarés par le plugin
# @capacitor-community/bluetooth-le (maxSdkVersion=30) : ne pas les redéclarer ici,
# sinon le manifest merger échoue.
for q in ['android.permission.READ_EXTERNAL_STORAGE', 'android.permission.WRITE_EXTERNAL_STORAGE']:
    if f'"{q}"' not in s:
        add += f'    <uses-permission android:name="{q}" android:maxSdkVersion="32" />\n'
add += '    <uses-feature android:name="android.hardware.location.gps" android:required="false" />\n'
add += '    <uses-feature android:name="android.hardware.bluetooth_le" android:required="false" />\n'
s = s.replace('</manifest>', add + '</manifest>')
if 'requestLegacyExternalStorage' not in s:
    s = s.replace('<application', '<application android:requestLegacyExternalStorage="true"', 1)
open(p, 'w', encoding='utf-8').write(s)
print('Manifeste patché')

# 2) MainActivity : garder la page (minuteur, sons) active quand l'écran est verrouillé
f = glob.glob('android/app/src/main/java/**/MainActivity.java', recursive=True)[0]
pkg = re.search(r'package\s+([\w.]+);', open(f, encoding='utf-8').read()).group(1)
open(f, 'w', encoding='utf-8').write(f'''package {pkg};

import android.webkit.WebView;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {{
    private void keepAlive() {{
        try {{
            WebView w = getBridge().getWebView();
            w.onResume();
            w.resumeTimers();
        }} catch (Exception e) {{ }}
    }}

    @Override
    public void onPause() {{
        super.onPause();
        keepAlive();
    }}

    @Override
    public void onStop() {{
        super.onStop();
        keepAlive();
    }}
}}
''')
print('MainActivity patché :', f)
