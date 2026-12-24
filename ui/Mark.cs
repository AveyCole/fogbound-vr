using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;

// Generate a complete Windows icon at build time. No asset downloads.
class Mark {
    static byte[] Draw(int n) {
        using (var canvas = new Bitmap(n,n,PixelFormat.Format32bppArgb))
        using (var g = Graphics.FromImage(canvas))
        using (var stream = new MemoryStream()) {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.ScaleTransform(n/128f,n/128f);
            using(var box = new GraphicsPath())
            using(var pine = new SolidBrush(Color.FromArgb(24,53,50)))
            using(var fog = new SolidBrush(Color.FromArgb(226,239,226)))
            using(var moon = new SolidBrush(Color.FromArgb(255,196,100))) {
                box.AddArc(2,2,44,44,180,90);
                box.AddArc(82,2,44,44,270,90);
                box.AddArc(82,82,44,44,0,90);
                box.AddArc(2,82,44,44,90,90);
                box.CloseFigure();
                g.FillPath(pine,box);
                g.FillEllipse(moon,66,19,39,39);
                Point[] tree={new Point(52,11),new Point(27,50),new Point(39,50),new Point(17,78),new Point(87,78),new Point(65,50),new Point(76,50)};
                g.FillPolygon(fog,tree);
                g.FillRectangle(fog,66,68,45,10);
                g.FillRectangle(fog,27,86,71,9);
                if(n>16)g.FillRectangle(fog,43,103,69,7);
            }
            canvas.Save(stream,ImageFormat.Png);
            return stream.ToArray();
        }
    }
    static void Main(string[] args) {
        using (var f = new BinaryWriter(File.Create(args[0]))) {
            int[] sizes={16,20,24,32,40,48,64,128,256};
            var images=new List<byte[]>();
            f.Write((ushort)0); f.Write((ushort)1); f.Write((ushort)sizes.Length);
            int offset=6+sizes.Length*16;
            foreach(var s in sizes) {
                var bytes=Draw(s);images.Add(bytes);
                f.Write((byte)s);f.Write((byte)s);f.Write((ushort)0);
                f.Write((ushort)1);f.Write((ushort)32);f.Write(bytes.Length);f.Write(offset);offset+=bytes.Length;
            }
            foreach(var bytes in images)f.Write(bytes);
        }
    }
}
