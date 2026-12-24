using System;
using System.IO;
using System.Text;
using System.Diagnostics;
using System.Collections.Generic;

static class Worker {
#if SELFTEST
    const string TESTFLAG=" --unsigned";   // the self test never touches a signing key
#else
    const string TESTFLAG="";
#endif
    static readonly string Home = AppDomain.CurrentDomain.BaseDirectory;
    static string Quote(string value) {
        // Windows paths cannot contain quotes. Double trailing backslashes at the closing quote.
        if (value.IndexOf('"') >= 0) throw new ArgumentException("Invalid path.");
        return "\"" + value + new string('\\',value.Length - value.TrimEnd('\\').Length) + "\"";
    }
    static ProcessStartInfo Start(string file,string arguments) {
        var s = new ProcessStartInfo(file,arguments);
        s.WorkingDirectory=Home;
        s.CreateNoWindow=true;
        s.UseShellExecute=false;
        s.RedirectStandardOutput=true;
        s.RedirectStandardError=true;
        s.StandardOutputEncoding=s.StandardErrorEncoding=Encoding.UTF8;
        s.EnvironmentVariables["PYTHONUTF8"]="1";
        s.EnvironmentVariables["PYTHONUNBUFFERED"]="1";
        s.EnvironmentVariables["PYTHONDONTWRITEBYTECODE"]="1";
        s.EnvironmentVariables["PYTHONIOENCODING"]="utf-8";
        return s;
    }
    static IEnumerable<string> Interpreters() {
        yield return Path.Combine(Home,"runtime","python.exe");
        yield return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows),"py.exe");
        foreach(string dir in (Environment.GetEnvironmentVariable("PATH")??"").Split(';')) {
            string d=dir.Trim().Trim('"');
            if(d.IndexOfAny(Path.GetInvalidPathChars())>=0 || d.Length<3 || d[1]!=':' || d[2]!='\\')continue;
            yield return Path.Combine(d,"py.exe");
            yield return Path.Combine(d,"python.exe");
        }
    }
    static ProcessStartInfo Python(string args) {
        var tried=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach(string path in Interpreters()) {
            if(!tried.Add(path)||!File.Exists(path))continue;
            var prefix=path.EndsWith("\\py.exe",StringComparison.OrdinalIgnoreCase)?"-3 ":"";
            try {
                using(var child=Process.Start(Start(path,prefix+"-c \"import sys;print('READY' if sys.version_info >= (3,10) else 'OLD')\""))) {
                    if(!child.WaitForExit(45000)){child.Kill();continue;}
                    if(child.ExitCode==0&&child.StandardOutput.ReadToEnd().Trim()=="READY")return Start(path,prefix+args);
                }
            } catch(System.ComponentModel.Win32Exception) {} catch(InvalidOperationException) {}
        }
        throw new FileNotFoundException("The runtime folder is missing. Extract the full builder folder and try again.");
    }
    public static int Run(string bin,string output,bool usb,Action<string> report) {
        if(!File.Exists(Path.Combine(Home,"engine.py")))throw new FileNotFoundException("Missing engine.py. Extract the full builder folder and try again.");
        var info=Python("engine.py --disc "+Quote(bin)+" --output "+Quote(output)+(usb?" --install":TESTFLAG));
        using(var child=new Process()) {
            child.StartInfo=info;
            DataReceivedEventHandler log=(s,e)=>{if(e.Data!=null)report(e.Data);};
            child.OutputDataReceived+=log;
            child.ErrorDataReceived+=log;
            child.Start();
            child.BeginOutputReadLine();child.BeginErrorReadLine();
            child.WaitForExit();
            return child.ExitCode;
        }
    }
}

