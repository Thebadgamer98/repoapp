plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// Beta build (CI sets BETA=1): installs beside the real app with its own ID, name and data, and updates from the "beta" release.
val beta = System.getenv("BETA") == "1"

android {
    namespace = "com.railhistory.app"
    compileSdk = 34

    defaultConfig {
        applicationId = if (beta) "com.thebadgamer.railhistory.beta" else "com.thebadgamer.railhistory"
        manifestPlaceholders["appLabel"] = if (beta) "Railway History BETA" else "Railway History"
        buildConfigField("String", "RELEASE_TAG", if (beta) "\"beta\"" else "\"latest\"")
        buildConfigField("String", "APK_NAME", if (beta) "\"RailwayHistoryBeta.apk\"" else "\"RailwayHistory.apk\"")
        buildConfigField("boolean", "IS_BETA", beta.toString())
        minSdk = 26
        targetSdk = 34
        // 64-bit phones and the x86_64 CI emulator only; drops the 32-bit libraries to keep the APK smaller.
        ndk { abiFilters += listOf("arm64-v8a", "x86_64") }
        versionCode = (System.getenv("GITHUB_RUN_NUMBER") ?: "1").toInt()
        versionName = "1.0." + (System.getenv("GITHUB_RUN_NUMBER") ?: "0")
        // No-login feedback relay (relay/worker.js). Empty means the app uses the GitHub-login route.
        val relay = (System.getenv("FEEDBACK_RELAY_URL") ?: "").replace("\"", "")
        buildConfigField("String", "FEEDBACK_RELAY_URL", "\"$relay\"")
    }

    signingConfigs {
        create("release") {
            // Fixed personal-use key so every build installs over the last one.
            storeFile = file("../signing/railhistory.jks")
            storePassword = "railhistory"
            keyAlias = "railhistory"
            keyPassword = "railhistory"
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("release")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    buildFeatures { buildConfig = true }
    // sherpa-onnx and onnxruntime-android both ship libonnxruntime.so; they are pinned to the same version (1.24.3).
    packaging { jniLibs { pickFirsts += "**/libonnxruntime.so" } }
    androidResources { noCompress += listOf("html", "json") }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.recyclerview:recyclerview:1.3.2")
    implementation("com.google.android.material:material:1.12.0")
    implementation("androidx.drawerlayout:drawerlayout:1.2.0")
    implementation("androidx.viewpager2:viewpager2:1.1.0")
    // Map download that keeps going with the app closed.
    implementation("androidx.work:work-runtime:2.9.1")
    // On-device neural read-aloud (Kokoro). The model itself is downloaded at runtime, never bundled.
    implementation("com.microsoft.onnxruntime:onnxruntime-android:1.24.3")
    // Piper voices: sherpa-onnx (Apache-2.0; bundles espeak-ng, GPL-3.0). The AAR is fetched by CI into app/libs, not committed.
    implementation(files("libs/sherpa-onnx-1.12.40.aar"))
    implementation("org.apache.commons:commons-compress:1.27.1")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20231013")
}
