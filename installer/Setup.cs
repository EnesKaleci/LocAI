using System;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Diagnostics;
using System.Reflection;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

sealed class Setup : Form {
    static readonly string root = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "LocAI", "2.3.0");
    static readonly Color mint = Color.FromArgb(116,229,199);
    Label headline, detail, phase;
    ProgressBar bar;
    Button start;
    bool running, ready;
    string log;
    Label Line(string text, int top, int height, float size, Color color) {
        var label = new Label {Text=text, ForeColor=color, Font=new Font("Segoe UI",size), AutoEllipsis=true};
        label.SetBounds(32,top,516,height);
        Controls.Add(label);
        return label;
    }
    Setup() {
        Text="LocAI Kurulum";
        ClientSize=new Size(580,408);
        StartPosition=FormStartPosition.CenterScreen;
        FormBorderStyle=FormBorderStyle.FixedDialog;
        MaximizeBox=false;
        BackColor=Color.FromArgb(15,23,34);
        Line("LocAI    /    WINDOWS x64     •     2.3.0",28,28,11,mint);
        headline=Line("LocAI’ı bilgisayarına kur",70,46,20,Color.White);
        detail=Line("İlk kurulum yaklaşık 20,42 GB indirir. 55 GB boş alan ve uyumlu NVIDIA ekran kartı önerilir. Kurulumdan sonra internet gerekmez.",126,82,11,Color.Gainsboro);
        bar=new ProgressBar{Maximum=100};
        bar.SetBounds(32,221,516,10);
        Controls.Add(bar);
        phase=Line("Kişisel klasörüne kurulur. Masaüstüne iki kısayol eklenir.",247,58,10,Color.LightGray);
        start=new Button {Text="Kurulumu başlat", BackColor=mint, ForeColor=BackColor, FlatStyle=FlatStyle.Flat, Font=new Font("Segoe UI",11,FontStyle.Bold)};
        start.SetBounds(32,323,516,50);
        Controls.Add(start);
        AcceptButton=start;
        start.Click+=Run;
        FormClosing+=(s,e)=>{if(running){e.Cancel=true;phase.Text="Kurulum devam ediyor. Bitince bu pencereyi kapatabilirsin.";}};
    }
    async void Run(object sender,EventArgs args) {
        try {
            if(ready) {
                Process.Start(new ProcessStartInfo(Path.Combine(root,"LocAI.cmd")){WorkingDirectory=root,UseShellExecute=true});
                Close();
                return;
            }
            running=true;
            start.Enabled=false;
            start.Text="Kuruluyor…";
            headline.Text="LocAI hazırlanıyor";
            detail.Text="Pencereyi açık tut. Bağlantı kesilirse tekrar deneyebilirsin. İndirilen parçalar tek tek doğrulanır.";
            phase.Text="Dosyalar hazırlanıyor…";
            await Task.Run((Action)Install);
            ready=true;
            bar.Value=100;
            headline.Text="Kurulum tamamlandı";
            detail.Text="Masaüstündeki LocAI ile başlat, LocAI Kapat ile durdur. İlk açılış biraz zaman alabilir.";
            phase.Text=root;
            start.Text="LocAI’ı aç";
        } catch(Exception ex) {
            headline.Text=ready?"Başlatılamadı":"Kurulum tamamlanamadı";
            detail.Text=ex.Message;
            phase.Text=log==null?root:"Kurulum günlüğü: "+log;
            start.Text="Tekrar dene";
        } finally {running=false;start.Enabled=true;}
    }
    void Install() {
        if(!Environment.Is64BitOperatingSystem) throw new Exception("64 bit Windows gerekiyor.");
        string marker=Path.Combine(root,".locai-installer");
        string done=Path.Combine(root,".locai-complete");
        if(Directory.Exists(root)&&!File.Exists(marker)&&Directory.GetFileSystemEntries(root).Length>0)
            throw new Exception("Hedef klasör dolu. Mevcut dosyalara dokunulmadı.");
        if(!File.Exists(marker)&&new DriveInfo(Path.GetPathRoot(root)).AvailableFreeSpace<55000000000L)
            throw new Exception("Diskte en az 55 GB boş alan aç ve tekrar dene.");
        Directory.CreateDirectory(root);
        File.WriteAllText(marker,"2.3.0");
        if(!File.Exists(done)) {
            using(var zip=new ZipArchive(Assembly.GetExecutingAssembly().GetManifestResourceStream("app.zip"),ZipArchiveMode.Read)) {
                foreach(var entry in zip.Entries) {
                    if(entry.FullName.EndsWith("/")||entry.Name.Length==0)continue;
                    string path=Path.GetFullPath(Path.Combine(root,entry.FullName));
                    if(!path.StartsWith(root+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase))throw new InvalidDataException();
                    Directory.CreateDirectory(Path.GetDirectoryName(path));
                    entry.ExtractToFile(path,true);
                }
            }
            log=Path.Combine(root,"install.log");
            var psi=new ProcessStartInfo(Path.Combine(Environment.SystemDirectory,@"WindowsPowerShell\v1.0\powershell.exe"),
                "-NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File tools\\Setup-LocAI.ps1"){
                WorkingDirectory=root,UseShellExecute=false,CreateNoWindow=true,RedirectStandardOutput=true,RedirectStandardError=true};
            using(var proc=new Process {StartInfo=psi})
            using(var file=new StreamWriter(log,false)) {
                int count=0;
                DataReceivedEventHandler receive=(s,e)=>{
                    if(e.Data==null)return;
                    lock(file) {
                        file.WriteLine(e.Data);
                        if(e.Data.StartsWith("["))count++;
                        int step=count;
                        if(e.Data.StartsWith("[")||e.Data.StartsWith("LocAI ")||e.Data.StartsWith("SHA256")) {
                            string msg=e.Data;
                            BeginInvoke((Action)(()=>{
                                bar.Value=msg.Contains("studio")?91:msg.Contains("vision")?80:Math.Max(bar.Value,Math.Min(75,step*75/40));
                                phase.Text=msg.StartsWith("[")?"Ana paket • "+step+" / 40   ·   İndirme ve doğrulama":msg;
                            }));
                        }
                    }
                };
                proc.OutputDataReceived+=receive;
                proc.ErrorDataReceived+=receive;
                proc.Start();
                proc.BeginOutputReadLine();
                proc.BeginErrorReadLine();
                proc.WaitForExit();
                if(proc.ExitCode!=0)throw new Exception("İnternet bağlantını ve boş disk alanını kontrol et. Tekrar denediğinde geçerli paketler korunur.");
            }
            File.WriteAllText(done,"2.3.0");
        }
        dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
        foreach(string name in new[]{"LocAI","LocAI-Kapat"}) {
            string path=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),name.Replace("-"," ")+".lnk");
            if(File.Exists(path)) {
                dynamic existing=shell.CreateShortcut(path);
                if(String.Equals((string)existing.TargetPath,Path.Combine(root,name+".cmd"),StringComparison.OrdinalIgnoreCase))continue;
                path=Path.ChangeExtension(path,null)+" 2.3.0.lnk";
            }
            if(File.Exists(path))continue;
            dynamic link=shell.CreateShortcut(path);
            link.TargetPath=Path.Combine(root,name+".cmd");
            link.WorkingDirectory=root;
            link.WindowStyle=7;
            link.Save();
        }
    }
    [STAThread]
    static void Main() {
        using(var guard=new Mutex(false,@"Local\LocAI_230_Installer")) {
            try {if(!guard.WaitOne(0)){MessageBox.Show("Kurulum zaten açık.");return;}} catch(AbandonedMutexException) {}
            Application.EnableVisualStyles();
            Application.Run(new Setup());
        }
    }
}
