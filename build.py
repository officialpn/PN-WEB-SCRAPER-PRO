#!/usr/bin/env python3
"""
PN WEB SCRAPER PRO - Android project generator + APK builder.

Requirements:
- Python 3
- Java/JDK 17
- Gradle 8.7 or newer in the Gradle 8.x line (AGP 8.6.1)
- Android SDK with platform-tools and Android SDK Platform 35
- ANDROID_HOME or ANDROID_SDK_ROOT set to the SDK directory

This creates a native Android app project and runs Gradle.
The PHP scraping API is a separate backend and must be hosted/configured.
"""

from pathlib import Path
import os
import shutil
import subprocess
import sys
import textwrap

PROJECT = Path.cwd() / "PNWebScraper"
PACKAGE = "com.pn.webscraper"
JAVA_DIR = PROJECT / "app" / "src" / "main" / "java" / "com" / "pn" / "webscraper"
MANIFEST_DIR = PROJECT / "app" / "src" / "main"
API_URL = "https://YOUR-DOMAIN.example/api/scrape.php"


def write_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).lstrip(), encoding="utf-8")


def check_environment():
    if shutil.which("java") is None:
        sys.exit("ERROR: Java not found. Install JDK 17 and make sure 'java' is in PATH.")
    if shutil.which("gradle") is None:
        sys.exit("ERROR: Gradle not found. Install a compatible Gradle 8.x release and add it to PATH.")

    sdk = os.environ.get("ANDROID_SDK_ROOT") or os.environ.get("ANDROID_HOME")
    if not sdk:
        sys.exit(
            "ERROR: Android SDK path is not set.\n"
            "Set ANDROID_HOME or ANDROID_SDK_ROOT to your Android SDK directory."
        )
    sdk_path = Path(sdk)
    if not sdk_path.exists():
        sys.exit(f"ERROR: Android SDK directory does not exist: {sdk_path}")
    if not (sdk_path / "platforms" / "android-35").exists():
        sys.exit(
            "ERROR: Android SDK Platform 35 is missing.\n"
            "Install 'Android SDK Platform 35' using sdkmanager, then run this script again."
        )


def create_project():
    if PROJECT.exists():
        print(f"[!] Existing folder found: {PROJECT}")
        answer = input("Replace it? Type YES to continue: ").strip()
        if answer != "YES":
            sys.exit("Cancelled. Existing project was not changed.")
        shutil.rmtree(PROJECT)

    write_file(PROJECT / "settings.gradle", """
        pluginManagement {
            repositories {
                google()
                mavenCentral()
                gradlePluginPortal()
            }
        }
        dependencyResolutionManagement {
            repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
            repositories {
                google()
                mavenCentral()
            }
        }
        rootProject.name = "PNWebScraper"
        include(":app")
    """)

    write_file(PROJECT / "build.gradle", """
        plugins {
            id 'com.android.application' version '8.6.1' apply false
        }
    """)

    write_file(PROJECT / "gradle.properties", """
        org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
        android.useAndroidX=true
    """)

    write_file(PROJECT / "app" / "build.gradle", """
        plugins {
            id 'com.android.application'
        }

        android {
            namespace 'com.pn.webscraper'
            compileSdk 35

            defaultConfig {
                applicationId 'com.pn.webscraper'
                minSdk 23
                targetSdk 35
                versionCode 1
                versionName '1.0'
            }
        }
    """)

    write_file(MANIFEST_DIR / "AndroidManifest.xml", """
        <manifest xmlns:android="http://schemas.android.com/apk/res/android">
            <uses-permission android:name="android.permission.INTERNET" />
            <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />

            <application
                android:allowBackup="false"
                android:label="PN WEB SCRAPER PRO"
                android:theme="@android:style/Theme.Material.NoActionBar"
                android:usesCleartextTraffic="false">
                <activity
                    android:name=".MainActivity"
                    android:exported="true">
                    <intent-filter>
                        <action android:name="android.intent.action.MAIN" />
                        <category android:name="android.intent.category.LAUNCHER" />
                    </intent-filter>
                </activity>
            </application>
        </manifest>
    """)

    write_file(JAVA_DIR / "MainActivity.java", f"""
        package {PACKAGE};

        import android.app.Activity;
        import android.app.DownloadManager;
        import android.content.Context;
        import android.net.Uri;
        import android.os.Bundle;
        import android.os.Environment;
        import android.view.Gravity;
        import android.view.View;
        import android.widget.Button;
        import android.widget.EditText;
        import android.widget.LinearLayout;
        import android.widget.ProgressBar;
        import android.widget.ScrollView;
        import android.widget.TextView;
        import android.graphics.Color;
        import android.graphics.Typeface;
        import org.json.JSONObject;
        import java.io.BufferedReader;
        import java.io.InputStream;
        import java.io.InputStreamReader;
        import java.io.OutputStream;
        import java.net.HttpURLConnection;
        import java.net.URL;

        public class MainActivity extends Activity {{
            // Replace this with your real PHP API URL before using scraping.
            private static final String API_URL = "{API_URL}";
            private EditText urlInput;
            private TextView statusText;
            private TextView logText;
            private ProgressBar progress;
            private Button scrapeButton;

            @Override
            protected void onCreate(Bundle state) {{
                super.onCreate(state);
                buildScreen();
            }}

            private int dp(float value) {{
                return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
            }}

            private TextView label(String value, int size) {{
                TextView t = new TextView(this);
                t.setText(value);
                t.setTextColor(Color.WHITE);
                t.setTextSize(size);
                t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
                return t;
            }}

            private void buildScreen() {{
                getWindow().setStatusBarColor(Color.rgb(9, 13, 25));
                getWindow().setNavigationBarColor(Color.rgb(9, 13, 25));

                ScrollView scroll = new ScrollView(this);
                scroll.setBackgroundColor(Color.rgb(9, 13, 25));
                LinearLayout root = new LinearLayout(this);
                root.setOrientation(LinearLayout.VERTICAL);
                root.setPadding(dp(22), dp(30), dp(22), dp(24));
                scroll.addView(root);

                TextView brand = label("PN WEB SCRAPER", 25);
                brand.setTextColor(Color.rgb(55, 190, 255));
                root.addView(brand);

                TextView subtitle = new TextView(this);
                subtitle.setText("PROFESSIONAL WEBSITE ZIP DOWNLOADER");
                subtitle.setTextColor(Color.LTGRAY);
                subtitle.setTextSize(11);
                subtitle.setPadding(0, dp(5), 0, dp(26));
                root.addView(subtitle);

                root.addView(label("Website URL", 16));
                urlInput = new EditText(this);
                urlInput.setSingleLine(true);
                urlInput.setHint("https://example.com");
                urlInput.setHintTextColor(Color.GRAY);
                urlInput.setTextColor(Color.WHITE);
                urlInput.setTextSize(15);
                urlInput.setPadding(dp(14), dp(12), dp(14), dp(12));
                urlInput.setBackgroundColor(Color.rgb(25, 34, 53));
                LinearLayout.LayoutParams inputParams =
                    new LinearLayout.LayoutParams(-1, dp(54));
                inputParams.topMargin = dp(10);
                root.addView(urlInput, inputParams);

                scrapeButton = new Button(this);
                scrapeButton.setText("START SCRAPING");
                scrapeButton.setTextColor(Color.WHITE);
                scrapeButton.setAllCaps(false);
                scrapeButton.setBackgroundTintList(
                    android.content.res.ColorStateList.valueOf(Color.rgb(0, 133, 220)));
                LinearLayout.LayoutParams buttonParams =
                    new LinearLayout.LayoutParams(-1, dp(54));
                buttonParams.topMargin = dp(18);
                root.addView(scrapeButton, buttonParams);

                progress = new ProgressBar(this, null,
                    android.R.attr.progressBarStyleHorizontal);
                progress.setMax(100);
                progress.setProgress(0);
                LinearLayout.LayoutParams progressParams =
                    new LinearLayout.LayoutParams(-1, dp(8));
                progressParams.topMargin = dp(22);
                root.addView(progress, progressParams);

                statusText = new TextView(this);
                statusText.setText("Ready. Enter a website URL to begin.");
                statusText.setTextColor(Color.rgb(180, 195, 215));
                statusText.setTextSize(13);
                statusText.setPadding(0, dp(12), 0, dp(18));
                root.addView(statusText);

                root.addView(label("ACTIVITY LOG", 14));
                logText = new TextView(this);
                logText.setTextColor(Color.rgb(105, 220, 170));
                logText.setTextSize(12);
                logText.setText("Waiting for a scraping task...");
                logText.setPadding(dp(14), dp(14), dp(14), dp(14));
                logText.setBackgroundColor(Color.rgb(18, 26, 41));
                LinearLayout.LayoutParams logParams =
                    new LinearLayout.LayoutParams(-1, dp(190));
                logParams.topMargin = dp(10);
                root.addView(logText, logParams);

                TextView note = new TextView(this);
                note.setText("Only scrape websites and content you are authorized to access. "
                    + "The PHP API must be configured on your own hosting.");
                note.setTextColor(Color.GRAY);
                note.setTextSize(11);
                note.setPadding(0, dp(20), 0, 0);
                root.addView(note);

                setContentView(scroll);

                scrapeButton.setOnClickListener(v -> startScrape());
            }}

            private void addLog(String line) {{
                logText.append("\\\\n" + line);
            }}

            private void startScrape() {{
                final String target = urlInput.getText().toString().trim();
                if (!(target.startsWith("https://") || target.startsWith("http://"))) {{
                    statusText.setText("Please enter a valid URL beginning with http:// or https://");
                    return;
                }}
                if (API_URL.contains("YOUR-DOMAIN.example")) {{
                    statusText.setText("API not configured. Edit API_URL in MainActivity.java first.");
                    addLog("[!] Add your hosted PHP API URL, then rebuild.");
                    return;
                }}

                scrapeButton.setEnabled(false);
                progress.setIndeterminate(true);
                statusText.setText("Connecting to scraper API...");
                logText.setText("[+] Request started");
                new Thread(() -> {{
                    HttpURLConnection connection = null;
                    try {{
                        URL api = new URL(API_URL);
                        connection = (HttpURLConnection) api.openConnection();
                        connection.setRequestMethod("POST");
                        connection.setConnectTimeout(20000);
                        connection.setReadTimeout(120000);
                        connection.setDoOutput(true);
                        connection.setRequestProperty("Content-Type", "application/json; charset=UTF-8");

                        JSONObject body = new JSONObject();
                        body.put("url", target);
                        byte[] payload = body.toString().getBytes("UTF-8");
                        OutputStream out = connection.getOutputStream();
                        out.write(payload);
                        out.flush();
                        out.close();

                        int code = connection.getResponseCode();
                        InputStream stream = (code >= 200 && code < 400)
                            ? connection.getInputStream() : connection.getErrorStream();
                        BufferedReader reader = new BufferedReader(new InputStreamReader(stream));
                        StringBuilder response = new StringBuilder();
                        String line;
                        while ((line = reader.readLine()) != null) response.append(line);
                        reader.close();

                        if (code < 200 || code >= 300) {{
                            throw new Exception("API returned HTTP " + code + ": " + response);
                        }}

                        JSONObject result = new JSONObject(response.toString());
                        if (!result.optBoolean("success", false)) {{
                            throw new Exception(result.optString("message", "Scraping failed."));
                        }}

                        String downloadUrl = result.optString("download_url", "");
                        if (downloadUrl.isEmpty()) {{
                            throw new Exception("API response is missing download_url.");
                        }}

                        runOnUiThread(() -> {{
                            statusText.setText("Scraping complete. Starting ZIP download...");
                            addLog("[✓] ZIP is ready");
                            DownloadManager.Request request =
                                new DownloadManager.Request(Uri.parse(downloadUrl));
                            request.setTitle("PN WEB SCRAPER - Website ZIP");
                            request.setDescription("Downloading scraped website archive");
                            request.setNotificationVisibility(
                                DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
                            request.setDestinationInExternalPublicDir(
                                Environment.DIRECTORY_DOWNLOADS, "PN_Website_Scrape.zip");
                            DownloadManager manager =
                                (DownloadManager) getSystemService(Context.DOWNLOAD_SERVICE);
                            manager.enqueue(request);
                            progress.setIndeterminate(false);
                            progress.setProgress(100);
                            statusText.setText("ZIP download started. Check your Downloads folder.");
                            addLog("[✓] Download added to Android Downloads");
                        }});
                    }} catch (Exception e) {{
                        final String message = e.getMessage() == null ? "Unknown error" : e.getMessage();
                        runOnUiThread(() -> {{
                            statusText.setText("Error: " + message);
                            addLog("[!] " + message);
                            progress.setIndeterminate(false);
                        }});
                    }} finally {{
                        if (connection != null) connection.disconnect();
                        runOnUiThread(() -> scrapeButton.setEnabled(true));
                    }}
                }}).start();
            }}
        }}
    """)

    print("[+] Android project files created.")


def build_apk():
    print("[+] Running Gradle build...")
    result = subprocess.run(
        ["gradle", "--no-daemon", "assembleDebug"],
        cwd=PROJECT,
        text=True
    )
    if result.returncode != 0:
        sys.exit("ERROR: Gradle build failed. Read the error above and check SDK/Gradle setup.")

    apk = PROJECT / "app" / "build" / "outputs" / "apk" / "debug" / "app-debug.apk"
    if not apk.exists():
        sys.exit("ERROR: Gradle finished but APK was not found.")

    destination = Path.cwd() / "PN_WEB_SCRAPER_PRO.apk"
    shutil.copy2(apk, destination)
    print(f"\n[SUCCESS] APK created: {destination}")
    print("Note: This is a debug APK. Configure your PHP API URL in MainActivity.java and rebuild.")
    print("Expected API JSON response: {\"success\":true,\"download_url\":\"https://your-site/path/file.zip\"}")


if __name__ == "__main__":
    print("=== PN WEB SCRAPER PRO APK BUILDER ===")
    check_environment()
    create_project()
    build_apk()
