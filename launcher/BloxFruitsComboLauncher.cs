using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Net;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;

[assembly: AssemblyTitle("Blox Fruits Combo Creator Launcher")]
[assembly: AssemblyDescription("Downloads and starts the latest Blox Fruits Combo Creator build.")]
[assembly: AssemblyProduct("Blox Fruits Combo Creator")]
[assembly: AssemblyCompany("Blox Fruits Combo Creator")]
[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.0")]

namespace BloxFruitsComboLauncher
{
    internal static class Program
    {
        internal const string LauncherVersion = "1.0.0";
        internal const string UserAgent = "BloxFruitsComboLauncher/1.0 (desktop launcher)";

        [STAThread]
        private static void Main(string[] args)
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            try
            {
                ServicePointManager.SecurityProtocol = ServicePointManager.SecurityProtocol | (SecurityProtocolType)3072;
            }
            catch
            {
                // Older runtimes may not expose TLS 1.2; the request will use the default.
            }

            try
            {
                LauncherConfig config = LauncherConfig.Load(LauncherPaths.ConfigFile);
                config.Validate();
                LauncherPaths paths = new LauncherPaths(config);
                paths.EnsureCreated();

                LauncherState state = LauncherState.Load(paths.StateFile);
                string cached = paths.FindCachedVersion(state);
                bool forceCheck = args.Any(a => string.Equals(a, "--check", StringComparison.OrdinalIgnoreCase));
                bool needCheck = forceCheck || string.IsNullOrEmpty(cached) || state.IsCheckStale(config.check_interval_hours);

                if (!needCheck && !string.IsNullOrEmpty(cached))
                {
                    LauncherForm.LaunchPayload(paths, cached);
                    return;
                }

                Application.Run(new LauncherForm(config, paths, state, cached, forceCheck));
            }
            catch (Exception error)
            {
                Log.Write(LauncherPaths.DefaultLogFile(), "FATAL", error.ToString());
                MessageBox.Show(
                    "The launcher could not start.\n\n" + error.Message,
                    "Blox Fruits Combo Creator",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
            }
        }
    }

    public sealed class LauncherConfig
    {
        public string manifest_url { get; set; }
        public string releases_page { get; set; }
        public string data_dir { get; set; }
        public string cache_dir { get; set; }
        public int check_interval_hours { get; set; }

        public LauncherConfig()
        {
            manifest_url = "";
            releases_page = "";
            data_dir = "";
            cache_dir = "";
            check_interval_hours = 6;
        }

        public static LauncherConfig Load(string path)
        {
            if (!File.Exists(path))
            {
                throw new InvalidOperationException(
                    "launcher.json was not found next to the launcher.\n\n" +
                    "Download the full launcher zip from the Releases page, or create " + path +
                    " with a manifest_url.");
            }
            string json = File.ReadAllText(path, Encoding.UTF8);
            JavaScriptSerializer serializer = new JavaScriptSerializer();
            LauncherConfig loaded = serializer.Deserialize<LauncherConfig>(json);
            if (loaded == null)
            {
                throw new InvalidOperationException("launcher.json is empty or invalid.");
            }
            if (loaded.check_interval_hours <= 0)
            {
                loaded.check_interval_hours = 6;
            }
            return loaded;
        }

        public void Validate()
        {
            if (string.IsNullOrWhiteSpace(manifest_url))
            {
                throw new InvalidOperationException("launcher.json is missing manifest_url.");
            }
            if (manifest_url.IndexOf("OWNER/REPO", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                throw new InvalidOperationException(
                    "This launcher has not been configured yet.\n\n" +
                    "Replace OWNER/REPO in launcher.json with your GitHub owner/repo, " +
                    "or download the launcher built by the release workflow.");
            }
            Uri uri;
            if (!Uri.TryCreate(manifest_url, UriKind.Absolute, out uri))
            {
                throw new InvalidOperationException("manifest_url is not a valid absolute URL.");
            }
            if (uri.Scheme != Uri.UriSchemeHttps && !(uri.IsLoopback && uri.Scheme == Uri.UriSchemeHttp))
            {
                throw new InvalidOperationException("manifest_url must use https (http is only allowed for localhost testing).");
            }
        }

        public static string Expand(string value, string fallback)
        {
            if (string.IsNullOrWhiteSpace(value))
            {
                return fallback;
            }
            return Environment.ExpandEnvironmentVariables(value.Trim());
        }
    }

    internal sealed class LauncherPaths
    {
        public string BaseDir { get; private set; }
        public string DataDir { get; private set; }
        public string CacheDir { get; private set; }
        public string VersionsDir { get; private set; }
        public string DownloadsDir { get; private set; }
        public string StateFile { get; private set; }
        public string LogFile { get; private set; }

        public static string ConfigFile
        {
            get { return Path.Combine(Path.GetDirectoryName(Application.ExecutablePath), "launcher.json"); }
        }

        public LauncherPaths(LauncherConfig config)
        {
            BaseDir = Path.GetDirectoryName(Application.ExecutablePath);
            DataDir = LauncherConfig.Expand(config.data_dir, DefaultDataDir());
            CacheDir = LauncherConfig.Expand(config.cache_dir, DefaultCacheDir());
            VersionsDir = Path.Combine(CacheDir, "versions");
            DownloadsDir = Path.Combine(CacheDir, "downloads");
            StateFile = Path.Combine(CacheDir, "state.json");
            LogFile = Path.Combine(CacheDir, "launcher.log");
        }

        public static string DefaultDataDir()
        {
            return Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "BloxFruitsComboBuilder");
        }

        public static string DefaultCacheDir()
        {
            return Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "BloxFruitsComboCreatorLauncher");
        }

        public static string DefaultLogFile()
        {
            return Path.Combine(DefaultCacheDir(), "launcher.log");
        }

        public void EnsureCreated()
        {
            Directory.CreateDirectory(DataDir);
            Directory.CreateDirectory(CacheDir);
            Directory.CreateDirectory(VersionsDir);
            Directory.CreateDirectory(DownloadsDir);
        }

        public string FindCachedVersion(LauncherState state)
        {
            if (state != null && !string.IsNullOrEmpty(state.current_version))
            {
                if (FindExeInDirectory(Path.Combine(VersionsDir, state.current_version)) != null)
                {
                    return state.current_version;
                }
            }

            if (!Directory.Exists(VersionsDir))
            {
                return null;
            }

            foreach (string directory in Directory.GetDirectories(VersionsDir)
                .OrderByDescending(d => VersionUtil.Parse(Path.GetFileName(d))))
            {
                if (Path.GetFileName(directory).IndexOf(".tmp-", StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    continue;
                }
                if (FindExeInDirectory(directory) != null)
                {
                    return Path.GetFileName(directory);
                }
            }
            return null;
        }

        public string FindPayloadExe(string version)
        {
            if (string.IsNullOrEmpty(version))
            {
                return null;
            }
            return FindExeInDirectory(Path.Combine(VersionsDir, version));
        }

        public static string FindExeInDirectory(string versionDirectory)
        {
            if (string.IsNullOrEmpty(versionDirectory) || !Directory.Exists(versionDirectory))
            {
                return null;
            }
            string direct = Path.Combine(versionDirectory, "BloxFruitsComboCreator.exe");
            if (File.Exists(direct))
            {
                return direct;
            }
            string nested = Path.Combine(versionDirectory, "BloxFruitsComboCreator", "BloxFruitsComboCreator.exe");
            if (File.Exists(nested))
            {
                return nested;
            }
            try
            {
                string[] matches = Directory.GetFiles(
                    versionDirectory,
                    "BloxFruitsComboCreator.exe",
                    SearchOption.AllDirectories);
                if (matches.Length > 0)
                {
                    return matches[0];
                }
            }
            catch (IOException)
            {
            }
            catch (UnauthorizedAccessException)
            {
            }
            return null;
        }
    }

    public sealed class LauncherState
    {
        public string current_version { get; set; }
        public string previous_version { get; set; }
        public string last_check_utc { get; set; }

        public LauncherState()
        {
            current_version = "";
            previous_version = "";
            last_check_utc = "";
        }

        public static LauncherState Load(string path)
        {
            try
            {
                if (File.Exists(path))
                {
                    string json = File.ReadAllText(path, Encoding.UTF8);
                    JavaScriptSerializer serializer = new JavaScriptSerializer();
                    LauncherState state = serializer.Deserialize<LauncherState>(json);
                    if (state != null)
                    {
                        return state;
                    }
                }
            }
            catch (Exception error)
            {
                Log.Write(Path.Combine(Path.GetDirectoryName(path), "launcher.log"), "WARN", "Could not read state: " + error.Message);
            }
            return new LauncherState();
        }

        public bool IsCheckStale(int hours)
        {
            if (string.IsNullOrWhiteSpace(last_check_utc))
            {
                return true;
            }
            DateTime parsed;
            if (!DateTime.TryParse(
                last_check_utc,
                CultureInfo.InvariantCulture,
                DateTimeStyles.RoundtripKind,
                out parsed))
            {
                return true;
            }
            return DateTime.UtcNow - parsed.ToUniversalTime() > TimeSpan.FromHours(hours);
        }

        public void Save(string path)
        {
            try
            {
                JavaScriptSerializer serializer = new JavaScriptSerializer();
                string json = serializer.Serialize(this);
                string temporary = path + ".tmp";
                File.WriteAllText(temporary, json, new UTF8Encoding(false));
                if (File.Exists(path))
                {
                    File.Delete(path);
                }
                File.Move(temporary, path);
            }
            catch (Exception error)
            {
                Log.Write(Path.Combine(Path.GetDirectoryName(path), "launcher.log"), "WARN", "Could not save state: " + error.Message);
            }
        }
    }

    public sealed class Manifest
    {
        public int schema_version { get; set; }
        public string version { get; set; }
        public string payload_url { get; set; }
        public string sha256 { get; set; }
        public long size { get; set; }
        public string min_launcher_version { get; set; }
        public string published_at { get; set; }
        public string notes { get; set; }

        public Manifest()
        {
            version = "";
            payload_url = "";
            sha256 = "";
            min_launcher_version = "1.0.0";
            published_at = "";
            notes = "";
        }

        public void Validate()
        {
            if (string.IsNullOrWhiteSpace(version))
            {
                throw new InvalidOperationException("The update manifest has no version.");
            }
            if (string.IsNullOrWhiteSpace(payload_url))
            {
                throw new InvalidOperationException("The update manifest has no payload_url.");
            }
            Uri uri;
            if (!Uri.TryCreate(payload_url, UriKind.Absolute, out uri))
            {
                throw new InvalidOperationException("The manifest payload_url is not a valid URL.");
            }
            if (uri.Scheme != Uri.UriSchemeHttps && !(uri.IsLoopback && uri.Scheme == Uri.UriSchemeHttp))
            {
                throw new InvalidOperationException("The manifest payload_url must use https.");
            }
            string hash = (sha256 ?? "").Trim();
            if (hash.Length != 64)
            {
                throw new InvalidOperationException("The update manifest has an invalid sha256.");
            }
            foreach (char c in hash)
            {
                if (!Uri.IsHexDigit(c))
                {
                    throw new InvalidOperationException("The update manifest has an invalid sha256.");
                }
            }
        }
    }

    internal static class VersionUtil
    {
        public static Version Parse(string value)
        {
            if (string.IsNullOrWhiteSpace(value))
            {
                return new Version(0, 0);
            }
            string text = value.Trim().TrimStart('v', 'V');
            int separator = text.IndexOfAny(new[] { '-', '+' });
            if (separator >= 0)
            {
                text = text.Substring(0, separator);
            }
            string[] parts = text.Split('.');
            int major;
            int minor;
            int build;
            int revision;
            int.TryParse(parts.Length > 0 ? parts[0] : "0", out major);
            int.TryParse(parts.Length > 1 ? parts[1] : "0", out minor);
            int.TryParse(parts.Length > 2 ? parts[2] : "0", out build);
            int.TryParse(parts.Length > 3 ? parts[3] : "0", out revision);
            return new Version(major, minor, build, revision);
        }

        public static bool IsNewer(string candidate, string current)
        {
            return Parse(candidate) > Parse(current);
        }
    }

    internal static class Log
    {
        public static void Write(string path, string level, string message)
        {
            try
            {
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                string line = string.Format(
                    CultureInfo.InvariantCulture,
                    "{0:yyyy-MM-ddTHH:mm:ss.fffZ} [{1}] {2}\r\n",
                    DateTime.UtcNow,
                    level,
                    message);
                File.AppendAllText(path, line, new UTF8Encoding(false));
            }
            catch
            {
                // Logging must never take down the launcher.
            }
        }
    }

    internal sealed class LauncherForm : Form
    {
        private readonly LauncherConfig config;
        private readonly LauncherPaths paths;
        private readonly LauncherState state;
        private readonly string cachedVersion;
        private readonly bool forceCheck;

        private readonly Label titleLabel;
        private readonly Label statusLabel;
        private readonly Label detailLabel;
        private readonly ProgressBar progressBar;
        private readonly Button cancelButton;
        private readonly Button retryButton;
        private readonly Button openButton;
        private readonly Button cachedButton;

        private WebClient downloadClient;
        private string temporaryZip;
        private Manifest manifest;
        private bool downloading;
        private bool closingAfterLaunch;

        public LauncherForm(
            LauncherConfig config,
            LauncherPaths paths,
            LauncherState state,
            string cachedVersion,
            bool forceCheck)
        {
            this.config = config;
            this.paths = paths;
            this.state = state;
            this.cachedVersion = cachedVersion;
            this.forceCheck = forceCheck;

            Text = "Blox Fruits Combo Creator";
            ClientSize = new Size(540, 255);
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            MinimizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Color.FromArgb(21, 23, 28);
            ForeColor = Color.FromArgb(241, 242, 244);
            Font = new Font("Segoe UI", 9F, FontStyle.Regular, GraphicsUnit.Point);
            try
            {
                Icon = System.Drawing.Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            }
            catch
            {
            }

            titleLabel = new Label();
            titleLabel.Text = "BLOX FRUITS COMBO CREATOR";
            titleLabel.Font = new Font("Segoe UI", 13F, FontStyle.Bold, GraphicsUnit.Point);
            titleLabel.ForeColor = Color.FromArgb(238, 240, 244);
            titleLabel.SetBounds(24, 22, 480, 28);

            Label subtitleLabel = new Label();
            subtitleLabel.Text = "Launcher";
            subtitleLabel.ForeColor = Color.FromArgb(140, 145, 156);
            subtitleLabel.SetBounds(24, 50, 480, 18);

            statusLabel = new Label();
            statusLabel.Text = "Preparing...";
            statusLabel.Font = new Font("Segoe UI", 10F, FontStyle.Bold, GraphicsUnit.Point);
            statusLabel.ForeColor = Color.FromArgb(241, 242, 244);
            statusLabel.SetBounds(24, 86, 490, 24);

            progressBar = new ProgressBar();
            progressBar.SetBounds(24, 118, 492, 15);
            progressBar.Style = ProgressBarStyle.Marquee;
            progressBar.MarqueeAnimationSpeed = 28;

            detailLabel = new Label();
            detailLabel.Text = "";
            detailLabel.ForeColor = Color.FromArgb(154, 159, 170);
            detailLabel.SetBounds(24, 142, 492, 42);

            cancelButton = MakeButton("Cancel", 420, 207, 96);
            cancelButton.Click += delegate { OnCancelClicked(); };

            retryButton = MakeButton("Retry", 318, 207, 96);
            retryButton.Visible = false;
            retryButton.Click += delegate { BeginCheck(); };

            openButton = MakeButton("Open downloads", 184, 207, 128);
            openButton.Visible = false;
            openButton.Click += delegate { OpenReleasesPage(); };

            cachedButton = MakeButton("Start saved version", 24, 207, 150);
            cachedButton.Visible = false;
            cachedButton.Click += delegate { LaunchCachedAndClose(); };

            Controls.Add(titleLabel);
            Controls.Add(subtitleLabel);
            Controls.Add(statusLabel);
            Controls.Add(progressBar);
            Controls.Add(detailLabel);
            Controls.Add(cancelButton);
            Controls.Add(retryButton);
            Controls.Add(openButton);
            Controls.Add(cachedButton);

            Shown += delegate { BeginCheck(); };
            FormClosing += OnFormClosing;
        }

        private Button MakeButton(string text, int x, int y, int width)
        {
            Button button = new Button();
            button.Text = text;
            button.SetBounds(x, y, width, 30);
            button.FlatStyle = FlatStyle.Flat;
            button.BackColor = Color.FromArgb(30, 33, 40);
            button.ForeColor = Color.FromArgb(225, 228, 234);
            button.FlatAppearance.BorderColor = Color.FromArgb(60, 64, 74);
            button.FlatAppearance.MouseOverBackColor = Color.FromArgb(41, 45, 54);
            button.Cursor = Cursors.Hand;
            return button;
        }

        private void BeginCheck()
        {
            if (downloading)
            {
                return;
            }
            retryButton.Visible = false;
            openButton.Visible = false;
            cachedButton.Visible = false;
            cancelButton.Visible = true;
            cancelButton.Text = "Cancel";
            progressBar.Visible = true;
            progressBar.Style = ProgressBarStyle.Marquee;
            progressBar.MarqueeAnimationSpeed = 28;
            statusLabel.Text = cachedVersion == null
                ? "Downloading the latest version..."
                : "Checking for updates...";
            detailLabel.Text = "";
            Log.Write(paths.LogFile, "INFO", "Checking manifest: " + config.manifest_url);

            Task.Factory
                .StartNew<Manifest>(FetchManifest)
                .ContinueWith(
                    task =>
                    {
                        if (IsDisposed)
                        {
                            return;
                        }
                        if (task.IsFaulted)
                        {
                            HandleCheckFailure(task.Exception);
                        }
                        else
                        {
                            HandleManifest(task.Result);
                        }
                    },
                    TaskScheduler.FromCurrentSynchronizationContext());
        }

        private Manifest FetchManifest()
        {
            HttpWebRequest request = (HttpWebRequest)WebRequest.Create(config.manifest_url);
            request.UserAgent = Program.UserAgent;
            request.Timeout = 7000;
            request.ReadWriteTimeout = 7000;
            request.AllowAutoRedirect = true;
            using (HttpWebResponse response = (HttpWebResponse)request.GetResponse())
            using (Stream stream = response.GetResponseStream())
            using (StreamReader reader = new StreamReader(stream, Encoding.UTF8))
            {
                string json = reader.ReadToEnd();
                JavaScriptSerializer serializer = new JavaScriptSerializer();
                Manifest parsed = serializer.Deserialize<Manifest>(json);
                if (parsed == null)
                {
                    throw new InvalidOperationException("The update manifest is empty.");
                }
                parsed.Validate();
                return parsed;
            }
        }

        private void HandleManifest(Manifest remote)
        {
            manifest = remote;
            state.last_check_utc = DateTime.UtcNow.ToString("o", CultureInfo.InvariantCulture);
            state.Save(paths.StateFile);

            if (!string.IsNullOrWhiteSpace(remote.min_launcher_version) &&
                VersionUtil.IsNewer(remote.min_launcher_version, Program.LauncherVersion))
            {
                ShowError(
                    "This release needs a newer launcher (v" + remote.min_launcher_version +
                    "). Download the latest launcher from the Releases page.",
                    false);
                return;
            }

            if (!string.IsNullOrEmpty(cachedVersion) && !VersionUtil.IsNewer(remote.version, cachedVersion))
            {
                Log.Write(paths.LogFile, "INFO", "Cached version " + cachedVersion + " is current.");
                LaunchCachedAndClose();
                return;
            }

            StartDownload(remote);
        }

        private void HandleCheckFailure(AggregateException exception)
        {
            Exception error = exception != null ? exception.GetBaseException() : null;
            string message = error != null ? error.Message : "Unknown error";
            Log.Write(paths.LogFile, "WARN", "Manifest check failed: " + message);

            if (!string.IsNullOrEmpty(cachedVersion))
            {
                statusLabel.Text = "Could not reach the update server.";
                detailLabel.Text = "Starting the saved version " + cachedVersion + ".";
                LaunchCachedAndClose();
                return;
            }
            ShowError("Could not download the update manifest.\n" + message, true);
        }

        private void StartDownload(Manifest remote)
        {
            statusLabel.Text = "Downloading version " + remote.version + "...";
            detailLabel.Text = "Preparing download...";
            progressBar.Visible = true;
            progressBar.Style = ProgressBarStyle.Blocks;
            progressBar.Value = 0;
            cancelButton.Text = "Cancel";
            cancelButton.Visible = true;

            temporaryZip = Path.Combine(paths.DownloadsDir, remote.version + ".zip.part");
            TryDeleteFile(temporaryZip);

            downloadClient = new WebClient();
            downloadClient.Headers.Add("User-Agent", Program.UserAgent);
            downloadClient.DownloadProgressChanged += OnDownloadProgress;
            downloadClient.DownloadFileCompleted += OnDownloadCompleted;
            downloading = true;
            try
            {
                downloadClient.DownloadFileAsync(new Uri(remote.payload_url), temporaryZip);
            }
            catch (Exception error)
            {
                downloading = false;
                ShowError("Could not start the download.\n" + error.Message, true);
            }
        }

        private void OnDownloadProgress(object sender, DownloadProgressChangedEventArgs eventArgs)
        {
            if (IsDisposed || !downloading)
            {
                return;
            }
            if (eventArgs.TotalBytesToReceive > 0)
            {
                progressBar.Style = ProgressBarStyle.Blocks;
                progressBar.Value = Math.Max(0, Math.Min(100, eventArgs.ProgressPercentage));
                detailLabel.Text = string.Format(
                    CultureInfo.InvariantCulture,
                    "{0:0.0} MB of {1:0.0} MB",
                    eventArgs.BytesReceived / 1048576.0,
                    eventArgs.TotalBytesToReceive / 1048576.0);
            }
            else
            {
                detailLabel.Text = string.Format(
                    CultureInfo.InvariantCulture,
                    "{0:0.0} MB downloaded",
                    eventArgs.BytesReceived / 1048576.0);
            }
        }

        private void OnDownloadCompleted(object sender, System.ComponentModel.AsyncCompletedEventArgs eventArgs)
        {
            if (IsDisposed)
            {
                TryDeleteFile(temporaryZip);
                return;
            }
            downloading = false;
            if (eventArgs.Cancelled)
            {
                TryDeleteFile(temporaryZip);
                if (!string.IsNullOrEmpty(cachedVersion))
                {
                    LaunchCachedAndClose();
                }
                else
                {
                    Close();
                }
                return;
            }
            if (eventArgs.Error != null)
            {
                Log.Write(paths.LogFile, "ERROR", "Download failed: " + eventArgs.Error.Message);
                TryDeleteFile(temporaryZip);
                ShowError("The download failed.\n" + eventArgs.Error.Message, true);
                return;
            }

            statusLabel.Text = "Verifying download...";
            detailLabel.Text = "Checking SHA-256...";
            progressBar.Style = ProgressBarStyle.Marquee;

            string expected = manifest.sha256.Trim().ToLowerInvariant();
            string zipPath = temporaryZip;
            long expectedSize = manifest.size;

            Task.Factory
                .StartNew(
                    delegate
                    {
                        if (expectedSize > 0)
                        {
                            long length = new FileInfo(zipPath).Length;
                            if (length != expectedSize)
                            {
                                throw new InvalidOperationException(
                                    string.Format(
                                        CultureInfo.InvariantCulture,
                                        "Downloaded size {0} does not match expected {1}.",
                                        length,
                                        expectedSize));
                            }
                        }
                        return ComputeSha256(zipPath);
                    })
                .ContinueWith(
                    task =>
                    {
                        if (IsDisposed)
                        {
                            return;
                        }
                        if (task.IsFaulted || !string.Equals(task.Result, expected, StringComparison.OrdinalIgnoreCase))
                        {
                            Exception error = task.IsFaulted ? task.Exception.GetBaseException() : null;
                            TryDeleteFile(temporaryZip);
                            ShowError(
                                "The downloaded file failed verification." +
                                (error != null ? "\n" + error.Message : ""),
                                true);
                            return;
                        }
                        ExtractAndInstall();
                    },
                    TaskScheduler.FromCurrentSynchronizationContext());
        }

        private static string ComputeSha256(string path)
        {
            using (SHA256 sha = SHA256.Create())
            using (FileStream stream = File.OpenRead(path))
            {
                byte[] hash = sha.ComputeHash(stream);
                StringBuilder builder = new StringBuilder(hash.Length * 2);
                foreach (byte value in hash)
                {
                    builder.Append(value.ToString("x2", CultureInfo.InvariantCulture));
                }
                return builder.ToString();
            }
        }

        private void ExtractAndInstall()
        {
            statusLabel.Text = "Installing version " + manifest.version + "...";
            detailLabel.Text = "Extracting files...";
            progressBar.Style = ProgressBarStyle.Marquee;
            retryButton.Visible = false;
            openButton.Visible = false;
            cachedButton.Visible = false;
            cancelButton.Visible = false;

            string version = manifest.version;
            string zipPath = temporaryZip;
            string versionsDir = paths.VersionsDir;
            string tempDirectory = Path.Combine(
                versionsDir,
                version + ".tmp-" + Guid.NewGuid().ToString("N"));

            Task.Factory
                .StartNew(
                    delegate
                    {
                        Directory.CreateDirectory(tempDirectory);
                        ZipFile.ExtractToDirectory(zipPath, tempDirectory);
                        string exe = LauncherPaths.FindExeInDirectory(tempDirectory);
                        if (exe == null)
                        {
                            throw new InvalidOperationException(
                                "The downloaded package does not contain BloxFruitsComboCreator.exe.");
                        }
                        return exe;
                    })
                .ContinueWith(
                    task =>
                    {
                        if (IsDisposed)
                        {
                            return;
                        }
                        if (task.IsFaulted)
                        {
                            TryDeleteDirectory(tempDirectory);
                            TryDeleteFile(temporaryZip);
                            ShowError(
                                "The update could not be installed.\n" +
                                task.Exception.GetBaseException().Message,
                                true);
                            return;
                        }

                        try
                        {
                            string finalDirectory = Path.Combine(paths.VersionsDir, version);
                            if (Directory.Exists(finalDirectory))
                            {
                                Directory.Delete(finalDirectory, true);
                            }
                            Directory.Move(tempDirectory, finalDirectory);

                            state.previous_version = state.current_version;
                            state.current_version = version;
                            state.last_check_utc = DateTime.UtcNow.ToString("o", CultureInfo.InvariantCulture);
                            state.Save(paths.StateFile);
                            TryDeleteFile(temporaryZip);
                            CleanupOldVersions();
                            Log.Write(paths.LogFile, "INFO", "Installed version " + version + ".");
                            LaunchAndClose(version);
                        }
                        catch (Exception error)
                        {
                            TryDeleteDirectory(tempDirectory);
                            ShowError("The update could not be installed.\n" + error.Message, true);
                        }
                    },
                    TaskScheduler.FromCurrentSynchronizationContext());
        }

        private void CleanupOldVersions()
        {
            try
            {
                HashSet<string> keep = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                if (!string.IsNullOrEmpty(state.current_version))
                {
                    keep.Add(state.current_version);
                }
                if (!string.IsNullOrEmpty(state.previous_version))
                {
                    keep.Add(state.previous_version);
                }
                foreach (string directory in Directory.GetDirectories(paths.VersionsDir))
                {
                    string name = Path.GetFileName(directory);
                    if (name.IndexOf(".tmp-", StringComparison.OrdinalIgnoreCase) >= 0)
                    {
                        TryDeleteDirectory(directory);
                        continue;
                    }
                    if (!keep.Contains(name))
                    {
                        TryDeleteDirectory(directory);
                    }
                }
            }
            catch (Exception error)
            {
                Log.Write(paths.LogFile, "WARN", "Cleanup failed: " + error.Message);
            }
        }

        private void OnCancelClicked()
        {
            if (downloading)
            {
                downloading = false;
                statusLabel.Text = "Cancelling...";
                try
                {
                    downloadClient.CancelAsync();
                }
                catch
                {
                }
                return;
            }
            Close();
        }

        private void LaunchCachedAndClose()
        {
            if (string.IsNullOrEmpty(cachedVersion))
            {
                Close();
                return;
            }
            LaunchAndClose(cachedVersion);
        }

        private void LaunchAndClose(string version)
        {
            try
            {
                closingAfterLaunch = true;
                LaunchPayload(paths, version);
                Close();
            }
            catch (Exception error)
            {
                closingAfterLaunch = false;
                Log.Write(paths.LogFile, "ERROR", "Launch failed: " + error.Message);
                ShowError("The app could not be started.\n" + error.Message, true);
            }
        }

        internal static void LaunchPayload(LauncherPaths paths, string version)
        {
            string exe = paths.FindPayloadExe(version);
            if (exe == null)
            {
                throw new InvalidOperationException("The selected app version is missing its executable.");
            }
            Directory.CreateDirectory(paths.DataDir);
            ProcessStartInfo startInfo = new ProcessStartInfo();
            startInfo.FileName = exe;
            startInfo.WorkingDirectory = Path.GetDirectoryName(exe);
            startInfo.UseShellExecute = false;
            startInfo.EnvironmentVariables["BLOXFRUITS_COMBO_DATA_DIR"] = paths.DataDir;
            Process.Start(startInfo);
        }

        private void ShowError(string message, bool canRetry)
        {
            progressBar.Visible = false;
            statusLabel.Text = "Update failed";
            detailLabel.Text = message;
            retryButton.Visible = canRetry;
            openButton.Visible = !string.IsNullOrWhiteSpace(config.releases_page);
            cachedButton.Visible = !string.IsNullOrEmpty(cachedVersion);
            cancelButton.Visible = true;
            cancelButton.Text = "Close";
        }

        private void OpenReleasesPage()
        {
            if (string.IsNullOrWhiteSpace(config.releases_page))
            {
                return;
            }
            try
            {
                Process.Start(config.releases_page);
            }
            catch (Exception error)
            {
                MessageBox.Show(
                    "Could not open the downloads page.\n" + error.Message,
                    "Blox Fruits Combo Creator",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Warning);
            }
        }

        private void OnFormClosing(object sender, FormClosingEventArgs eventArgs)
        {
            if (closingAfterLaunch)
            {
                return;
            }
            if (downloading)
            {
                downloading = false;
                try
                {
                    downloadClient.CancelAsync();
                }
                catch
                {
                }
            }
        }

        private static void TryDeleteFile(string path)
        {
            try
            {
                if (!string.IsNullOrEmpty(path) && File.Exists(path))
                {
                    File.Delete(path);
                }
            }
            catch
            {
            }
        }

        private static void TryDeleteDirectory(string path)
        {
            try
            {
                if (!string.IsNullOrEmpty(path) && Directory.Exists(path))
                {
                    Directory.Delete(path, true);
                }
            }
            catch
            {
            }
        }
    }
}
