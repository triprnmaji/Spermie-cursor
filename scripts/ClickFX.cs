using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

namespace TadpoleClickFX
{
    internal static class Native
    {
        public const int WH_MOUSE_LL = 14;
        public const int WM_LBUTTONDOWN = 0x0201;
        public const int WM_RBUTTONDOWN = 0x0204;

        public const int WS_EX_LAYERED = 0x00080000;
        public const int WS_EX_TRANSPARENT = 0x00000020;
        public const int WS_EX_TOPMOST = 0x00000008;
        public const int WS_EX_TOOLWINDOW = 0x00000080;
        public const int WS_EX_NOACTIVATE = 0x08000000;

        public const int SW_HIDE = 0;
        public const uint SWP_NOSIZE = 0x0001;
        public const uint SWP_NOMOVE = 0x0002;
        public const uint SWP_NOACTIVATE = 0x0010;
        public const uint SWP_SHOWWINDOW = 0x0040;
        public static readonly IntPtr HWND_TOPMOST = new IntPtr(-1);

        public const byte AC_SRC_OVER = 0x00;
        public const byte AC_SRC_ALPHA = 0x01;
        public const int ULW_ALPHA = 0x00000002;

        public delegate IntPtr LowLevelMouseProc(int nCode, IntPtr wParam, IntPtr lParam);

        [StructLayout(LayoutKind.Sequential)]
        public struct POINT
        {
            public int x;
            public int y;
        }

        [StructLayout(LayoutKind.Sequential)]
        public struct SIZE
        {
            public int cx;
            public int cy;
        }

        [StructLayout(LayoutKind.Sequential)]
        public struct MSLLHOOKSTRUCT
        {
            public POINT pt;
            public uint mouseData;
            public uint flags;
            public uint time;
            public IntPtr dwExtraInfo;
        }

        [StructLayout(LayoutKind.Sequential, Pack = 1)]
        public struct BLENDFUNCTION
        {
            public byte BlendOp;
            public byte BlendFlags;
            public byte SourceConstantAlpha;
            public byte AlphaFormat;
        }

        [DllImport("user32.dll", SetLastError = true)]
        public static extern IntPtr SetWindowsHookEx(int idHook, LowLevelMouseProc lpfn, IntPtr hMod, uint dwThreadId);

        [DllImport("user32.dll", SetLastError = true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool UnhookWindowsHookEx(IntPtr hhk);

        [DllImport("user32.dll")]
        public static extern IntPtr CallNextHookEx(IntPtr hhk, int nCode, IntPtr wParam, IntPtr lParam);

        [DllImport("kernel32.dll", CharSet = CharSet.Auto, SetLastError = true)]
        public static extern IntPtr GetModuleHandle(string lpModuleName);

        [DllImport("user32.dll")]
        public static extern uint GetDoubleClickTime();

        [DllImport("user32.dll", SetLastError = true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool UpdateLayeredWindow(
            IntPtr hwnd,
            IntPtr hdcDst,
            ref POINT pptDst,
            ref SIZE psize,
            IntPtr hdcSrc,
            ref POINT pptSrc,
            int crKey,
            ref BLENDFUNCTION pblend,
            int dwFlags);

        [DllImport("user32.dll")]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);

        [DllImport("user32.dll", SetLastError = true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool SetWindowPos(
            IntPtr hWnd,
            IntPtr hWndInsertAfter,
            int X,
            int Y,
            int cx,
            int cy,
            uint uFlags);

        [DllImport("user32.dll", SetLastError = true)]
        public static extern IntPtr GetDC(IntPtr hWnd);

        [DllImport("user32.dll")]
        public static extern int ReleaseDC(IntPtr hWnd, IntPtr hDC);

        [DllImport("gdi32.dll", SetLastError = true)]
        public static extern IntPtr CreateCompatibleDC(IntPtr hDC);

        [DllImport("gdi32.dll", SetLastError = true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool DeleteDC(IntPtr hdc);

        [DllImport("gdi32.dll")]
        public static extern IntPtr SelectObject(IntPtr hDC, IntPtr hObject);

        [DllImport("gdi32.dll", SetLastError = true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool DeleteObject(IntPtr hObject);

        [DllImport("user32.dll", SetLastError = true)]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool SetProcessDpiAwarenessContext(IntPtr dpiContext);

        [DllImport("user32.dll")]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool SetProcessDPIAware();

        [DllImport("user32.dll")]
        [return: MarshalAs(UnmanagedType.Bool)]
        public static extern bool DestroyIcon(IntPtr handle);

        public static readonly IntPtr DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = new IntPtr(-4);
    }

    internal enum FxTheme
    {
        White,
        Cyan
    }

    internal sealed class RippleEffect
    {
        public int X;
        public int Y;
        public long StartTick;
        public int DelayMs;
        public int DurationMs;
        public float StartRadius;
        public float EndRadius;
        public float StartStroke;
        public float EndStroke;
        public Color CoreColor;
        public Color HaloColor;
    }

    internal sealed class BubbleEffect
    {
        public float OriginX;
        public float OriginY;
        public float Vx;
        public float Vy;
        public float Gravity;
        public float Radius;
        public long StartTick;
        public int DurationMs;
        public Color FillColor;
        public Color OutlineColor;
    }

    internal sealed class OverlayForm : Form
    {
        private readonly List<RippleEffect> _ripples = new List<RippleEffect>();
        private readonly List<BubbleEffect> _bubbles = new List<BubbleEffect>();
        private readonly System.Windows.Forms.Timer _timer;
        private readonly Stopwatch _clock = Stopwatch.StartNew();
        private readonly Random _rng = new Random();

        private IntPtr _hookId = IntPtr.Zero;
        private readonly Native.LowLevelMouseProc _hookProc;

        private long _lastLeftClickTick = -10000;
        private int _lastLeftClickX;
        private int _lastLeftClickY;
        private bool _isVisible;

        public bool Paused { get; private set; }
        public FxTheme Theme { get; set; }
        public bool LastLayeredUpdateOk { get; private set; }
        public int LastWin32Error { get; private set; }

        public OverlayForm(FxTheme initialTheme)
        {
            Theme = initialTheme;
            FormBorderStyle = FormBorderStyle.None;
            ShowInTaskbar = false;
            TopMost = true;
            StartPosition = FormStartPosition.Manual;
            Bounds = new Rectangle(0, 0, 1, 1);

            _timer = new System.Windows.Forms.Timer { Interval = 15 };
            _timer.Tick += OnTick;

            _hookProc = HookCallback;
        }

        protected override CreateParams CreateParams
        {
            get
            {
                CreateParams cp = base.CreateParams;
                cp.ExStyle |= Native.WS_EX_LAYERED
                            | Native.WS_EX_TRANSPARENT
                            | Native.WS_EX_TOPMOST
                            | Native.WS_EX_TOOLWINDOW
                            | Native.WS_EX_NOACTIVATE;
                return cp;
            }
        }

        protected override bool ShowWithoutActivation
        {
            get { return true; }
        }

        public bool InstallHook()
        {
            if (_hookId != IntPtr.Zero) return true;

            using (Process curProcess = Process.GetCurrentProcess())
            using (ProcessModule curModule = curProcess.MainModule)
            {
                IntPtr hMod = Native.GetModuleHandle(curModule != null ? curModule.ModuleName : null);
                _hookId = Native.SetWindowsHookEx(Native.WH_MOUSE_LL, _hookProc, hMod, 0);
            }

            if (_hookId == IntPtr.Zero)
            {
                _hookId = Native.SetWindowsHookEx(Native.WH_MOUSE_LL, _hookProc, IntPtr.Zero, 0);
            }
            return _hookId != IntPtr.Zero;
        }

        public void UninstallHook()
        {
            if (_hookId != IntPtr.Zero)
            {
                Native.UnhookWindowsHookEx(_hookId);
                _hookId = IntPtr.Zero;
            }
        }

        public void TogglePause()
        {
            Paused = !Paused;
        }

        public void TriggerDemoDoubleClick(int x, int y)
        {
            SpawnDoubleClick(x, y);
        }

        public void TriggerDemoRightClick(int x, int y)
        {
            HandleRightClick(x, y);
        }

        private IntPtr HookCallback(int nCode, IntPtr wParam, IntPtr lParam)
        {
            if (nCode >= 0 && !Paused)
            {
                int msg = wParam.ToInt32();
                if (msg == Native.WM_LBUTTONDOWN || msg == Native.WM_RBUTTONDOWN)
                {
                    var info = (Native.MSLLHOOKSTRUCT)Marshal.PtrToStructure(lParam, typeof(Native.MSLLHOOKSTRUCT));
                    int px = info.pt.x;
                    int py = info.pt.y;

                    try
                    {
                        if (IsHandleCreated && !IsDisposed)
                        {
                            BeginInvoke((Action)(() =>
                            {
                                if (msg == Native.WM_LBUTTONDOWN)
                                    HandleLeftClick(px, py);
                                else
                                    HandleRightClick(px, py);
                            }));
                        }
                    }
                    catch
                    {
                        // Abaikan race saat form sedang ditutup
                    }
                }
            }
            return Native.CallNextHookEx(_hookId, nCode, wParam, lParam);
        }

        private void HandleLeftClick(int x, int y)
        {
            long now = _clock.ElapsedMilliseconds;
            uint dblMs = Math.Min(550u, Math.Max(200u, Native.GetDoubleClickTime()));
            Size dblSize = SystemInformation.DoubleClickSize;

            bool isDouble = (now - _lastLeftClickTick) <= dblMs
                         && Math.Abs(x - _lastLeftClickX) <= Math.Max(12, dblSize.Width * 2)
                         && Math.Abs(y - _lastLeftClickY) <= Math.Max(12, dblSize.Height * 2);

            if (isDouble)
            {
                _lastLeftClickTick = -10000;
                SpawnDoubleClick(x, y);
            }
            else
            {
                _lastLeftClickTick = now;
                _lastLeftClickX = x;
                _lastLeftClickY = y;
                SpawnSingleClick(x, y);
            }
        }

        private void GetThemeColors(out Color primary, out Color accent, out Color halo)
        {
            if (Theme == FxTheme.White)
            {
                primary = Color.FromArgb(248, 252, 255);
                accent = Color.FromArgb(85, 222, 255);
                halo = Color.FromArgb(14, 42, 64);
            }
            else
            {
                primary = Color.FromArgb(165, 245, 255);
                accent = Color.FromArgb(255, 130, 242);
                halo = Color.FromArgb(68, 14, 64);
            }
        }

        private void SpawnSplashBubbles(
            int x,
            int y,
            long now,
            int count,
            float minDist,
            float maxDist,
            float minRadius,
            float maxRadius,
            float upwardBoost,
            float gravity,
            int durationMs,
            Color primary,
            Color accent,
            Color halo)
        {
            double baseAngle = _rng.NextDouble() * Math.PI * 2.0;
            for (int i = 0; i < count; i++)
            {
                double ang = baseAngle + i * (Math.PI * 2.0 / count) + (_rng.NextDouble() - 0.5) * 0.45;
                float dist = minDist + (float)_rng.NextDouble() * (maxDist - minDist);
                _bubbles.Add(new BubbleEffect
                {
                    OriginX = x,
                    OriginY = y,
                    Vx = (float)Math.Cos(ang) * dist,
                    Vy = (float)Math.Sin(ang) * dist - upwardBoost,
                    Gravity = gravity,
                    Radius = minRadius + (float)_rng.NextDouble() * (maxRadius - minRadius),
                    StartTick = now,
                    DurationMs = durationMs + _rng.Next(90),
                    FillColor = (i % 2 == 0) ? primary : accent,
                    OutlineColor = halo,
                });
            }
        }

        private void SpawnSingleClick(int x, int y)
        {
            long now = _clock.ElapsedMilliseconds;
            Color primary, accent, halo;
            GetThemeColors(out primary, out accent, out halo);

            _ripples.Add(new RippleEffect
            {
                X = x,
                Y = y,
                StartTick = now,
                DelayMs = 0,
                DurationMs = 250,
                StartRadius = 4f,
                EndRadius = 28f,
                StartStroke = 2.4f,
                EndStroke = 0.7f,
                CoreColor = primary,
                HaloColor = halo,
            });

            SpawnSplashBubbles(
                x, y, now,
                count: 3,
                minDist: 12f, maxDist: 22f,
                minRadius: 1.6f, maxRadius: 2.6f,
                upwardBoost: 4f, gravity: 4f,
                durationMs: 240,
                primary: primary, accent: accent, halo: halo);

            EnsureAnimating();
        }

        private void SpawnDoubleClick(int x, int y)
        {
            long now = _clock.ElapsedMilliseconds;
            Color primary, accent, halo;
            GetThemeColors(out primary, out accent, out halo);

            _ripples.Add(new RippleEffect
            {
                X = x,
                Y = y,
                StartTick = now,
                DelayMs = 0,
                DurationMs = 340,
                StartRadius = 4f,
                EndRadius = 36f,
                StartStroke = 2.8f,
                EndStroke = 0.8f,
                CoreColor = accent,
                HaloColor = halo,
            });

            _ripples.Add(new RippleEffect
            {
                X = x,
                Y = y,
                StartTick = now,
                DelayMs = 65,
                DurationMs = 360,
                StartRadius = 4f,
                EndRadius = 44f,
                StartStroke = 2.2f,
                EndStroke = 0.6f,
                CoreColor = primary,
                HaloColor = halo,
            });

            SpawnSplashBubbles(
                x, y, now,
                count: 7,
                minDist: 22f, maxDist: 42f,
                minRadius: 2.2f, maxRadius: 4.0f,
                upwardBoost: 8f, gravity: 10f,
                durationMs: 360,
                primary: primary, accent: accent, halo: halo);

            EnsureAnimating();
        }

        private void HandleRightClick(int x, int y)
        {
            long now = _clock.ElapsedMilliseconds;
            Color primary, accent, halo;
            GetThemeColors(out primary, out accent, out halo);

            // Klik kanan: efek "muncrat" lebih ramai (double splash ring + semburan tetesan)
            _ripples.Add(new RippleEffect
            {
                X = x,
                Y = y,
                StartTick = now,
                DelayMs = 0,
                DurationMs = 300,
                StartRadius = 4f,
                EndRadius = 34f,
                StartStroke = 2.8f,
                EndStroke = 0.8f,
                CoreColor = accent,
                HaloColor = halo,
            });

            _ripples.Add(new RippleEffect
            {
                X = x,
                Y = y,
                StartTick = now,
                DelayMs = 50,
                DurationMs = 330,
                StartRadius = 5f,
                EndRadius = 44f,
                StartStroke = 2.0f,
                EndStroke = 0.6f,
                CoreColor = primary,
                HaloColor = halo,
            });

            SpawnSplashBubbles(
                x, y, now,
                count: 10,
                minDist: 24f, maxDist: 50f,
                minRadius: 2.2f, maxRadius: 4.6f,
                upwardBoost: 12f, gravity: 16f,
                durationMs: 380,
                primary: primary, accent: accent, halo: halo);

            EnsureAnimating();
        }

        private void EnsureAnimating()
        {
            if (!_timer.Enabled)
            {
                _timer.Start();
            }
            RenderFrame();
        }

        private void OnTick(object sender, EventArgs e)
        {
            RenderFrame();
        }

        private void RenderFrame()
        {
            long now = _clock.ElapsedMilliseconds;

            _ripples.RemoveAll(r => (now - r.StartTick) >= (r.DelayMs + r.DurationMs));
            _bubbles.RemoveAll(b => (now - b.StartTick) >= b.DurationMs);

            if (_ripples.Count == 0 && _bubbles.Count == 0)
            {
                _timer.Stop();
                if (_isVisible)
                {
                    Native.ShowWindow(Handle, Native.SW_HIDE);
                    _isVisible = false;
                }
                return;
            }

            float minX = float.MaxValue, minY = float.MaxValue;
            float maxX = float.MinValue, maxY = float.MinValue;

            foreach (var r in _ripples)
            {
                float pad = r.EndRadius + 10f;
                minX = Math.Min(minX, r.X - pad);
                minY = Math.Min(minY, r.Y - pad);
                maxX = Math.Max(maxX, r.X + pad);
                maxY = Math.Max(maxY, r.Y + pad);
            }
            foreach (var b in _bubbles)
            {
                float pad = 68f;
                minX = Math.Min(minX, b.OriginX - pad);
                minY = Math.Min(minY, b.OriginY - pad);
                maxX = Math.Max(maxX, b.OriginX + pad);
                maxY = Math.Max(maxY, b.OriginY + pad);
            }

            int left = (int)Math.Floor(minX);
            int top = (int)Math.Floor(minY);
            int width = Math.Max(2, (int)Math.Ceiling(maxX - minX));
            int height = Math.Max(2, (int)Math.Ceiling(maxY - minY));

            using (var bmp = new Bitmap(width, height, PixelFormat.Format32bppPArgb))
            using (var g = Graphics.FromImage(bmp))
            {
                g.SmoothingMode = SmoothingMode.AntiAlias;
                g.Clear(Color.Transparent);

                foreach (var r in _ripples)
                {
                    long elapsed = now - r.StartTick - r.DelayMs;
                    if (elapsed < 0) continue;

                    float t = Math.Min(1f, (float)elapsed / r.DurationMs);
                    float ease = 1f - (float)Math.Pow(1f - t, 3.0);
                    float radius = r.StartRadius + (r.EndRadius - r.StartRadius) * ease;
                    float stroke = r.StartStroke + (r.EndStroke - r.StartStroke) * ease;
                    int alpha = Math.Max(0, Math.Min(255, (int)(230f * (1f - t) * (1f - t * 0.4f))));

                    float lx = r.X - left;
                    float ly = r.Y - top;

                    int haloAlpha = Math.Max(0, (int)(alpha * 0.45f));
                    using (var haloPen = new Pen(Color.FromArgb(haloAlpha, r.HaloColor), stroke + 1.8f))
                    {
                        g.DrawEllipse(haloPen, lx - radius, ly - radius, radius * 2f, radius * 2f);
                    }
                    using (var corePen = new Pen(Color.FromArgb(alpha, r.CoreColor), stroke))
                    {
                        g.DrawEllipse(corePen, lx - radius, ly - radius, radius * 2f, radius * 2f);
                    }
                }

                foreach (var b in _bubbles)
                {
                    long elapsed = now - b.StartTick;
                    if (elapsed < 0) continue;

                    float t = Math.Min(1f, (float)elapsed / b.DurationMs);
                    float ease = 1f - (float)Math.Pow(1f - t, 2.4);
                    float bx = b.OriginX - left + b.Vx * ease;
                    float by = b.OriginY - top + b.Vy * ease + (b.Gravity * t * t);
                    float br = b.Radius * (1f - 0.45f * t);
                    int alpha = Math.Max(0, Math.Min(255, (int)(240f * (1f - t * t))));

                    using (var pen = new Pen(Color.FromArgb((int)(alpha * 0.72f), b.OutlineColor), 1.1f))
                    using (var brush = new SolidBrush(Color.FromArgb(alpha, b.FillColor)))
                    {
                        g.FillEllipse(brush, bx - br, by - br, br * 2f, br * 2f);
                        g.DrawEllipse(pen, bx - br, by - br, br * 2f, br * 2f);
                    }
                }

                PushLayeredBitmap(bmp, left, top);
            }
        }

        private void PushLayeredBitmap(Bitmap bmp, int screenX, int screenY)
        {
            IntPtr screenDc = Native.GetDC(IntPtr.Zero);
            IntPtr memDc = Native.CreateCompatibleDC(screenDc);
            IntPtr hBitmap = IntPtr.Zero;
            IntPtr oldBitmap = IntPtr.Zero;

            try
            {
                hBitmap = bmp.GetHbitmap(Color.FromArgb(0));
                oldBitmap = Native.SelectObject(memDc, hBitmap);

                var topPos = new Native.POINT { x = screenX, y = screenY };
                var size = new Native.SIZE { cx = bmp.Width, cy = bmp.Height };
                var srcPos = new Native.POINT { x = 0, y = 0 };
                var blend = new Native.BLENDFUNCTION
                {
                    BlendOp = Native.AC_SRC_OVER,
                    BlendFlags = 0,
                    SourceConstantAlpha = 255,
                    AlphaFormat = Native.AC_SRC_ALPHA,
                };

                LastLayeredUpdateOk = Native.UpdateLayeredWindow(
                    Handle,
                    screenDc,
                    ref topPos,
                    ref size,
                    memDc,
                    ref srcPos,
                    0,
                    ref blend,
                    Native.ULW_ALPHA);
                LastWin32Error = LastLayeredUpdateOk ? 0 : Marshal.GetLastWin32Error();

                if (!_isVisible)
                {
                    Native.SetWindowPos(
                        Handle,
                        Native.HWND_TOPMOST,
                        0, 0, 0, 0,
                        Native.SWP_NOMOVE | Native.SWP_NOSIZE | Native.SWP_NOACTIVATE | Native.SWP_SHOWWINDOW);
                    _isVisible = true;
                }
            }
            finally
            {
                Native.ReleaseDC(IntPtr.Zero, screenDc);
                if (hBitmap != IntPtr.Zero)
                {
                    Native.SelectObject(memDc, oldBitmap);
                    Native.DeleteObject(hBitmap);
                }
                Native.DeleteDC(memDc);
            }
        }
    }

    internal static class Program
    {
        private static bool HasArg(string[] args, string flag)
        {
            foreach (string a in args)
            {
                if (string.Equals(a, flag, StringComparison.OrdinalIgnoreCase))
                    return true;
            }
            return false;
        }

        private static FxTheme DetectTheme(string[] args)
        {
            for (int i = 0; i < args.Length; i++)
            {
                if (string.Equals(args[i], "--theme", StringComparison.OrdinalIgnoreCase) && i + 1 < args.Length)
                {
                    if (string.Equals(args[i + 1], "cyan", StringComparison.OrdinalIgnoreCase))
                        return FxTheme.Cyan;
                    if (string.Equals(args[i + 1], "white", StringComparison.OrdinalIgnoreCase))
                        return FxTheme.White;
                }
            }

            try
            {
                using (RegistryKey key = Registry.CurrentUser.OpenSubKey(@"Control Panel\Cursors"))
                {
                    string arrow = key != null ? key.GetValue("Arrow") as string : null;
                    if (!string.IsNullOrEmpty(arrow) && arrow.IndexOf(@"\cyan\", StringComparison.OrdinalIgnoreCase) >= 0)
                        return FxTheme.Cyan;
                }
            }
            catch
            {
                // Abaikan jika gagal membaca registry
            }

            return FxTheme.White;
        }

        private static Icon CreateTrayIcon()
        {
            using (var bmp = new Bitmap(32, 32, PixelFormat.Format32bppArgb))
            using (var g = Graphics.FromImage(bmp))
            {
                g.SmoothingMode = SmoothingMode.AntiAlias;
                g.Clear(Color.Transparent);

                using (var ringPen = new Pen(Color.FromArgb(95, 225, 255), 2.2f))
                {
                    g.DrawEllipse(ringPen, 3, 3, 25, 25);
                }
                using (var ol = new Pen(Color.FromArgb(16, 24, 34), 3.6f) { StartCap = LineCap.Round, EndCap = LineCap.Round })
                using (var body = new Pen(Color.White, 2.0f) { StartCap = LineCap.Round, EndCap = LineCap.Round })
                {
                    var pts = new[] { new PointF(11, 11), new PointF(17, 15), new PointF(20, 21), new PointF(24, 24) };
                    g.DrawCurve(ol, pts);
                    g.DrawCurve(body, pts);
                }
                using (var olBrush = new SolidBrush(Color.FromArgb(16, 24, 34)))
                using (var headBrush = new SolidBrush(Color.White))
                {
                    g.FillEllipse(olBrush, 6, 6, 10, 10);
                    g.FillEllipse(headBrush, 7.5f, 7.5f, 7, 7);
                }

                IntPtr hIcon = bmp.GetHicon();
                try
                {
                    using (Icon temp = Icon.FromHandle(hIcon))
                    {
                        return (Icon)temp.Clone();
                    }
                }
                finally
                {
                    Native.DestroyIcon(hIcon);
                }
            }
        }

        [STAThread]
        private static int Main(string[] args)
        {
            try
            {
                Native.SetProcessDpiAwarenessContext(Native.DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
            }
            catch
            {
                try { Native.SetProcessDPIAware(); } catch { }
            }

            if (HasArg(args, "--self-test"))
            {
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                using (var testOverlay = new OverlayForm(DetectTheme(args)))
                {
                    IntPtr _ = testOverlay.Handle;
                    bool hookOk = testOverlay.InstallHook();
                    Point p = Cursor.Position;
                    testOverlay.TriggerDemoRightClick(p.X, p.Y);
                    bool drawOk = testOverlay.LastLayeredUpdateOk;
                    int err = testOverlay.LastWin32Error;
                    testOverlay.UninstallHook();
                    Console.WriteLine("SELF_TEST hookOk={0} drawOk={1} err={2}", hookOk, drawOk, err);
                    return (hookOk && drawOk) ? 0 : 1;
                }
            }

            using (var mutex = new Mutex(false, @"Local\SpermieCursorClickFX"))
            {
                bool acquired = false;
                try
                {
                    acquired = mutex.WaitOne(1500, false);
                }
                catch (AbandonedMutexException)
                {
                    acquired = true;
                }
                if (!acquired)
                {
                    return 0;
                }

                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);

                FxTheme initialTheme = DetectTheme(args);
                using (var stopEvent = new EventWaitHandle(false, EventResetMode.ManualReset, @"Local\SpermieClickFX_Stop"))
                using (var overlay = new OverlayForm(initialTheme))
                using (Icon trayIcon = CreateTrayIcon())
                {
                    stopEvent.Reset();
                    IntPtr _ = overlay.Handle;
                    if (!overlay.InstallHook())
                    {
                        MessageBox.Show(
                            "Gagal memasang global mouse hook (WH_MOUSE_LL).",
                            "Spermie ClickFX",
                            MessageBoxButtons.OK,
                            MessageBoxIcon.Error);
                        return 1;
                    }

                    var menu = new ContextMenuStrip();
                    var statusItem = new ToolStripMenuItem("Spermie ClickFX (Aktif)") { Enabled = false };
                    var pauseItem = new ToolStripMenuItem("Pause Efek");
                    var themeWhiteItem = new ToolStripMenuItem("Tema: White (Cyan Ripple)") { Checked = initialTheme == FxTheme.White };
                    var themeCyanItem = new ToolStripMenuItem("Tema: Cyan (Magenta Ripple)") { Checked = initialTheme == FxTheme.Cyan };
                    var demoLeftItem = new ToolStripMenuItem("Test Double-Click Ripple");
                    var demoRightItem = new ToolStripMenuItem("Test Click Kanan Muncrat");
                    var exitItem = new ToolStripMenuItem("Keluar (Exit)");

                    pauseItem.Click += (s, e) =>
                    {
                        overlay.TogglePause();
                        pauseItem.Text = overlay.Paused ? "Lanjutkan Efek" : "Pause Efek";
                        statusItem.Text = overlay.Paused ? "Spermie ClickFX (Paused)" : "Spermie ClickFX (Aktif)";
                    };

                    themeWhiteItem.Click += (s, e) =>
                    {
                        overlay.Theme = FxTheme.White;
                        themeWhiteItem.Checked = true;
                        themeCyanItem.Checked = false;
                    };

                    themeCyanItem.Click += (s, e) =>
                    {
                        overlay.Theme = FxTheme.Cyan;
                        themeWhiteItem.Checked = false;
                        themeCyanItem.Checked = true;
                    };

                    demoLeftItem.Click += (s, e) =>
                    {
                        Point p = Cursor.Position;
                        overlay.TriggerDemoDoubleClick(p.X, p.Y);
                    };

                    demoRightItem.Click += (s, e) =>
                    {
                        Point p = Cursor.Position;
                        overlay.TriggerDemoRightClick(p.X, p.Y);
                    };

                    var tray = new NotifyIcon
                    {
                        Icon = trayIcon,
                        Text = "Spermie ClickFX",
                        ContextMenuStrip = menu,
                        Visible = true,
                    };

                    exitItem.Click += (s, e) =>
                    {
                        tray.Visible = false;
                        overlay.UninstallHook();
                        Application.Exit();
                    };

                    menu.Items.AddRange(new ToolStripItem[]
                    {
                        statusItem,
                        new ToolStripSeparator(),
                        pauseItem,
                        themeWhiteItem,
                        themeCyanItem,
                        demoLeftItem,
                        demoRightItem,
                        new ToolStripSeparator(),
                        exitItem,
                    });

                    RegisteredWaitHandle stopWait = ThreadPool.RegisterWaitForSingleObject(
                        stopEvent,
                        (state, timedOut) =>
                        {
                            try
                            {
                                if (overlay.IsHandleCreated && !overlay.IsDisposed)
                                {
                                    overlay.BeginInvoke((Action)(() =>
                                    {
                                        tray.Visible = false;
                                        overlay.UninstallHook();
                                        Application.Exit();
                                    }));
                                }
                            }
                            catch
                            {
                                // Abaikan jika sudah keluar
                            }
                        },
                        null,
                        -1,
                        true);

                    try
                    {
                        Application.Run();
                    }
                    finally
                    {
                        stopWait.Unregister(null);
                        tray.Visible = false;
                        overlay.UninstallHook();
                        try { mutex.ReleaseMutex(); } catch { }
                    }
                }
            }

            return 0;
        }
    }
}
