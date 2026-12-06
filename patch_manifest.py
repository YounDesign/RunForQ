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
# anciennes versions d'Android : Bluetooth classique + stockage partagé (Documents/Fractionne)
# (BLUETOOTH et BLUETOOTH_ADMIN sont déjà déclarés par le plugin Bluetooth : ne pas les redéclarer, sinon conflit de fusion)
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

# --- Build "release" signé avec la même clé fixe (même signature => mise à jour sans désinstaller) ---
import os
g = 'android/app/build.gradle'
t = open(g, encoding='utf-8').read()
if 'fractionneRelease' not in t:
    t = re.sub(r'android\s*\{', '''android {
    signingConfigs {
        fractionneRelease {
            storeFile file(System.getProperty("user.home") + "/.android/debug.keystore")
            storePassword "android"
            keyAlias "androiddebugkey"
            keyPassword "android"
        }
    }''', t, count=1)
    t = re.sub(r'buildTypes\s*\{\s*release\s*\{', '''buildTypes {
        release {
            signingConfig signingConfigs.fractionneRelease
            debuggable false''', t, count=1)
    t = re.sub(r'versionCode\s+\d+', 'versionCode ' + os.environ.get('GITHUB_RUN_NUMBER', '1'), t, count=1)
    open(g, 'w', encoding='utf-8').write(t)
    print('Signature release configurée, versionCode =', os.environ.get('GITHUB_RUN_NUMBER', '1'))
