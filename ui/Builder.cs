using System;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;
using System.Collections.Generic;
using System.Diagnostics;
using System.Threading;
using System.Reflection;
[assembly:AssemblyTitle("Fogbound Builder")]
[assembly:AssemblyProduct("Fogbound Builder")]
[assembly:AssemblyVersion("0.6.0.0")]

sealed class Builder : Form {
    const int W=728, H=540;
    readonly Color ink=Color.FromArgb(28,49,46),muted=Color.FromArgb(78,96,90),accent=Color.FromArgb(20,86,75),line=Color.FromArgb(199,209,202);
    readonly Color paper=Color.FromArgb(247,248,244);
    readonly float zoom;
    readonly TextBox disc,folder;
    readonly Button browse,dest,build;
    readonly CheckBox usb;
    readonly Label status;
    readonly LinkLabel open;
    readonly Panel bar;
    readonly ToolTip hint=new ToolTip();
    readonly Queue<string> messages=new Queue<string>();
    readonly Queue<string> pending=new Queue<string>();
    readonly System.Windows.Forms.Timer tick=new System.Windows.Forms.Timer();
    readonly string defaultBuilds=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Fogbound Builder","Builds");
    string lastOutput;
    bool busy,done;
    string badgeText="UNOFFICIAL";
    int result;
    TextBox logBox;

    int Px(int n){return (int)Math.Round(n*zoom);}
    Font Face(float n,bool bold=false){return new Font(bold?"Segoe UI Semibold":"Segoe UI",n*zoom,FontStyle.Regular,GraphicsUnit.Pixel);}
    T Add<T>(T c,int x,int y,int w,int h) where T:Control {
        c.Bounds=new Rectangle(Px(x),Px(y),Px(w),Px(h));Controls.Add(c);return c;
    }
    Label Caption(string text,int x,int y,int width,int height,float size,bool bold,Color color) {
        return Add(new Label{Text=text,Font=Face(size,bold),ForeColor=color,TextAlign=ContentAlignment.MiddleLeft,AutoEllipsis=true,UseMnemonic=false},x,y,width,height);
    }
    Button ActionButton(string text,int x,int y,int width,int height,bool dark) {
        var c=Add(new Button{Text=text,FlatStyle=FlatStyle.Flat,Font=Face(dark?16:14,true),Cursor=Cursors.Hand,
            BackColor=dark?accent:Color.White,ForeColor=dark?Color.White:ink,UseVisualStyleBackColor=false},x,y,width,height);
        c.FlatAppearance.BorderColor=dark?accent:line;
        c.FlatAppearance.MouseOverBackColor=dark?Color.FromArgb(15,68,60):Color.FromArgb(238,243,239);
        return c;
    }
    LinkLabel Link(string text,int x,int y,int width) {
        return Add(new LinkLabel{Text=text,LinkColor=accent,ActiveLinkColor=ink,VisitedLinkColor=accent,Font=Face(14,true),LinkBehavior=LinkBehavior.HoverUnderline,TextAlign=ContentAlignment.MiddleLeft},x,y,width,26);
    }
    TextBox Field(string title,int y) {
        var box=Add(new TextBox{BorderStyle=BorderStyle.None,Font=Face(15),ForeColor=ink,BackColor=Color.White,AccessibleName=title},46,y+10,496,22);
        box.TextChanged+=(s,e)=>{if(!busy)ResetStatus();};
        return box;
    }
    Builder(){
        AutoScaleMode=AutoScaleMode.None;
        using(var g=CreateGraphics())zoom=(float)Math.Min(g.DpiX/96.0,Math.Min((Screen.FromControl(this).WorkingArea.Height-65.0)/H,(Screen.FromControl(this).WorkingArea.Width-22.0)/W));
        Text="Fogbound Builder";
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;
        StartPosition=FormStartPosition.CenterScreen;
        DoubleBuffered=true;
        ClientSize=new Size(Px(W),Px(H));BackColor=paper;
        Caption("Game disc",32,152,160,24,16,true,ink);
        Caption("US PlayStation image  (.bin)",418,152,278,24,14,false,muted).TextAlign=ContentAlignment.MiddleRight;
        disc=Field("Game disc",184);
        browse=ActionButton("Choose file",568,184,128,42,false);
        browse.Click+=(s,e)=>ChooseFile();
        Caption("APK output folder",32,245,340,24,16,true,ink);
        folder=Field("APK output folder",277);
        dest=ActionButton("Browse",568,277,128,42,false);
        dest.Click+=(s,e)=>ChooseFolder();
        usb=Add(new CheckBox{Text="  Install on Quest via USB",Font=Face(16,true),ForeColor=ink,Cursor=Cursors.Hand},32,339,420,30);
        usb.CheckedChanged+=(s,e)=>{if(!busy)ResetStatus();};
        Caption("Copies the disc into a separate app. Leaves it closed and your saves untouched.",55,370,646,23,14,false,muted);
        Caption("The first build downloads public source code from GitHub, about 67 MB. Your disc is never uploaded.",55,391,630,23,14,false,muted);
        status=Caption("",32,447,430,25,15,true,ink);
        bar=Add(new Panel{BackColor=accent,Visible=false},0,431,1,3);
        Link("Build log",32,477,98).LinkClicked+=(s,e)=>ShowLog();
        open=Link("Open folder",132,477,150);
        open.LinkClicked+=(s,e)=>{
            if(!String.IsNullOrEmpty(lastOutput)&&Directory.Exists(lastOutput)) {
                try{Process.Start(new ProcessStartInfo(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows),"explorer.exe"),"\""+lastOutput+"\""){UseShellExecute=false});}
                catch(Exception ex){Notice(ex.Message);}
            }
        };
        build=ActionButton("Build APK",478,450,218,52,true);
        build.Click+=(s,e)=>StartBuild();
        folder.Text=defaultBuilds;
        string home=AppDomain.CurrentDomain.BaseDirectory;
        try {
            string conf=Path.Combine(home,"reference.json");
            if(File.Exists(conf)){
                var match=System.Text.RegularExpressions.Regex.Match(File.ReadAllText(conf),"\"version\"\\s*:\\s*\"([a-zA-Z0-9_-]{1,24})\"");
                if(match.Success)badgeText+="     /     "+match.Groups[1].Value.ToUpperInvariant();
            }
            string prefs=Path.Combine(home,"defaults.txt");
            if(File.Exists(prefs)){
                var fields=File.ReadAllLines(prefs);
                if(fields.Length>0&&File.Exists(fields[0]))disc.Text=fields[0];
                if(fields.Length>1&&Directory.Exists(fields[1]))folder.Text=fields[1];
            }
        } catch(IOException){} catch(UnauthorizedAccessException){}
        AcceptButton=build;
        AllowDrop=true;
        DragEnter+=(s,e)=>{if(!busy&&e.Data.GetDataPresent(DataFormats.FileDrop))e.Effect=DragDropEffects.Copy;};
        DragDrop+=(s,e)=>{
            var files=e.Data.GetData(DataFormats.FileDrop) as string[];
            if(!busy&&files!=null&&files.Length==1)disc.Text=files[0];
        };
        FormClosing+=(s,e)=>{if(busy&&e.CloseReason==CloseReason.UserClosing){e.Cancel=true;Notice("Keep this window open while the build is running.");}};
        FormClosed+=(s,e)=>{tick.Dispose();hint.Dispose();};
        tick.Interval=100;tick.Tick+=(s,e)=>Flush();
        ResetStatus();
    }
    protected override void OnPaint(PaintEventArgs e){
        base.OnPaint(e);if(zoom<=0)return;
        Graphics g=e.Graphics;
        using(var rim=new SolidBrush(line))
        using(var white=new SolidBrush(Color.White)){
            foreach(int y in new[]{184,277}){
                g.FillRectangle(rim,Px(32),Px(y),Px(524),Px(42));
                g.FillRectangle(white,Px(32)+1,Px(y)+1,Px(524)-2,Px(42)-2);
            }
            g.FillRectangle(rim,0,Px(431),Width,1);
        }
        var state=g.Save();g.ScaleTransform(zoom,zoom);
        g.SetClip(new Rectangle(0,0,W,128));
        g.SmoothingMode=SmoothingMode.AntiAlias;
        using(var sky=new LinearGradientBrush(new Point(-1,0),new Point(752,0),ink,Color.FromArgb(153,179,167)))
            g.FillRectangle(sky,0,0,W,128);
        using(var moon=new SolidBrush(Color.FromArgb(255,216,155)))g.FillEllipse(moon,554,23,56,56);
        var rand=new Random(948);
        for(int layer=0;layer<3;layer++){
            using(var paint=new SolidBrush(new[]{Color.FromArgb(85,114,102),Color.FromArgb(50,82,73),Color.FromArgb(24,54,49)}[layer])){
                for(int x=300;x<W+20;x+=rand.Next(3,8)){
                    int ground=Math.Min(129,(int)(93+layer*17+Math.Sin(x*0.017+layer*0.65)*17));
                    float height=rand.Next(13,43)*(1+0.35f*layer);
                    if(x>600)height+=(x-600)*0.36f;
                    g.FillRectangle(paint,x-4,ground-height*.21f,10,100);
                    for(int branch=0;branch<7;branch++){
                        float tip=ground-height+branch*height*0.105f,half=height*(0.044f+branch*.021f);
                        g.FillPolygon(paint,new[]{new PointF(x,tip),new PointF(x-half,tip+height*.195f),new PointF(x,tip+height*.17f),new PointF(x+half,tip+height*.195f)});
                    }
                }
            }
            if(layer<2)using(var haze=new LinearGradientBrush(new Point(0,-1),new Point(0,129),Color.FromArgb(0,221,233,219),Color.FromArgb(156,221,233,219))){
                g.FillRectangle(haze,300,0,450,128);
            }
        }
        using(var dark=new SolidBrush(ink))g.FillRectangle(dark,0,0,303,128);
        using(var blend=new LinearGradientBrush(new Point(301,0),new Point(532,0),ink,Color.FromArgb(0,ink)))g.FillRectangle(blend,302,0,228,128);
        g.Restore(state);
        using(var title=Face(34,true))
        using(var body=Face(15))
        using(var badge=Face(12,true)){
            TextRenderer.DrawText(g,badgeText,badge,new Point(Px(30),Px(16)),Color.FromArgb(255,210,143));
            TextRenderer.DrawText(g,"Fogbound Builder",title,new Point(Px(25),Px(34)),Color.White);
            TextRenderer.DrawText(g,"Build your own Quest app from your own game disc.",body,new Point(Px(29),Px(85)),Color.FromArgb(219,233,226));
        }
    }
    void ChooseFile(){
        using(var dialog=new OpenFileDialog{Title="Choose your US PlayStation disc image",Filter="Raw disc images (*.bin)|*.bin",RestoreDirectory=true}){
            if(dialog.ShowDialog(this)==DialogResult.OK)disc.Text=dialog.FileName;
        }
    }
    void ChooseFolder(){
        using(var dialog=new FolderBrowserDialog{Description="Choose where to save your APK",SelectedPath=folder.Text}){
            if(dialog.ShowDialog(this)==DialogResult.OK)folder.Text=dialog.SelectedPath;
        }
    }
    void SetStatus(string text,bool error=false){status.Text=text;status.ForeColor=error?Color.FromArgb(156,60,32):ink;hint.SetToolTip(status,text);}
    void ResetStatus(){
        SetStatus(String.IsNullOrWhiteSpace(disc.Text)?"Choose or drop your disc image to begin.":"Ready to check your disc.");
        build.Text=usb.Checked?"Build and install":"Build APK";
        bar.Visible=false;open.Visible=false;
    }
    void Notice(string text){MessageBox.Show(this,text,Text,MessageBoxButtons.OK,MessageBoxIcon.Information);}
    void ShowLog(){
        if(logBox!=null&&!logBox.IsDisposed){logBox.FindForm().Activate();return;}
        var window=new Form{Text="Build log",Icon=Icon,StartPosition=FormStartPosition.CenterParent,ClientSize=new Size(Px(700),Px(360)),ShowInTaskbar=false};
        logBox=new TextBox{Dock=DockStyle.Fill,Multiline=true,ReadOnly=true,ScrollBars=ScrollBars.Both,WordWrap=false,Font=new Font("Consolas",13*zoom,FontStyle.Regular,GraphicsUnit.Pixel),BackColor=ink,ForeColor=paper,BorderStyle=BorderStyle.None};
        logBox.Text=messages.Count>0?String.Join(Environment.NewLine,messages.ToArray())+Environment.NewLine:"No build has started.";
        window.Controls.Add(logBox);window.Show(this);
    }
    void StartBuild(){
        if(busy)return;
        if(String.IsNullOrWhiteSpace(disc.Text)){ChooseFile();if(String.IsNullOrWhiteSpace(disc.Text))return;}
        string path,output;bool install=usb.Checked;
        try{
            path=Path.GetFullPath(disc.Text.Trim().Trim('"'));
            if(!File.Exists(path)||!path.EndsWith(".bin",StringComparison.OrdinalIgnoreCase))throw new IOException("Choose an existing .bin image.");
            if(String.IsNullOrWhiteSpace(folder.Text))throw new IOException("Choose your output folder.");
            output=Path.GetFullPath(folder.Text.Trim().Trim('"'));
            if(File.Exists(output))throw new IOException("Choose a folder for the APK.");
        }catch(Exception ex){Notice(ex.Message);return;}
        foreach(Control c in new Control[]{disc,folder,browse,dest,usb,build})c.Enabled=false;
        busy=true;done=false;build.Text="Building…";SetStatus("Starting the local build…");
        messages.Clear();if(logBox!=null&&!logBox.IsDisposed)logBox.Clear();
        lastOutput=output;open.Visible=false;bar.Width=Px(2);bar.Visible=true;
        tick.Start();
        ThreadPool.QueueUserWorkItem(delegate{
            int code=-1;
            try{code=Worker.Run(path,output,install,Message);}
            catch(Exception ex){Message(ex.Message);}
            lock(pending){result=code;done=true;}
        });
    }
    void Message(string text){
        lock(pending){if(pending.Count>=5000)pending.Dequeue();pending.Enqueue(text);}
    }
    void Flush(){
        bool finished;string[] lines;
        lock(pending){lines=pending.ToArray();pending.Clear();finished=done;}
        foreach(string text in lines) {
            messages.Enqueue(text);while(messages.Count>800)messages.Dequeue();
            if(text.StartsWith("PROGRESS ",StringComparison.Ordinal)){
                var parts=text.Split(new[]{' '},3);
                int n;
                if(parts.Length==3&&int.TryParse(parts[1],out n)&&n>=0&&n<=100){
                    bar.Width=Px(W*n/100);SetStatus(n+"%   "+parts[2]);
                }
            }
        }
        if(lines.Length>0&&logBox!=null&&!logBox.IsDisposed){
            logBox.Text=String.Join(Environment.NewLine,messages.ToArray())+Environment.NewLine;
            logBox.SelectionStart=logBox.TextLength;logBox.ScrollToCaret();
        }
        if(!finished)return;
        tick.Stop();busy=false;
        foreach(Control c in new Control[]{disc,folder,browse,dest,usb,build})c.Enabled=true;
        ResetStatus();
        open.Visible=Directory.Exists(lastOutput);
        if(result==0){
            bar.Width=Px(W);bar.Visible=true;SetStatus(usb.Checked?"Installed on Quest. The app is closed.":"Your signed APK is ready.");
        }else{
            SetStatus("Build stopped. See the build log for details.",true);
#if !SELFTEST
            ShowLog();
#endif
        }
    }
    [STAThread] static int Main(string[] args){
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        using(var form=new Builder()){
#if SELFTEST
            form.folder.Text=args[1];IntPtr handle=form.Handle;foreach(Control c in form.Controls)handle=c.Handle;
            using(var bmp=new Bitmap(form.Width,form.Height)){
                form.DrawToBitmap(bmp,new Rectangle(Point.Empty,bmp.Size));bmp.Save("preview.png");
            }
            form.disc.Text=args[0];form.folder.Text=args[1];
            form.usb.Checked=args.Length>2;
            form.StartBuild();
            for(int i=0;form.busy&&i<72000;i++){Thread.Sleep(50);form.Flush();}
            foreach(string msg in form.messages)Console.WriteLine(msg);
            Console.WriteLine(form.status.Text);
            return form.busy?99:form.result;
#else
            Application.Run(form);return 0;
#endif
        }
    }
}



