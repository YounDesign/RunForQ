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
]
add = ''
for q in perms:
    if q not in s:
        add += f'    <uses-permission android:name="{q}" />\n'
add += '    <uses-feature android:name="android.hardware.location.gps" android:required="false" />\n'
s = s.replace('</manifest>', add + '</manifest>')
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
