using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;

namespace BloxFruitsComboLauncher
{
    internal static class Theme
    {
        public static readonly Color Background = Color.FromArgb(16, 17, 21);
        public static readonly Color TitleBar = Color.FromArgb(21, 23, 28);
        public static readonly Color Panel = Color.FromArgb(23, 25, 30);
        public static readonly Color PanelRaised = Color.FromArgb(29, 32, 38);
        public static readonly Color Border = Color.FromArgb(48, 51, 59);
        public static readonly Color BorderSoft = Color.FromArgb(45, 48, 55);
        public static readonly Color Text = Color.FromArgb(241, 242, 244);
        public static readonly Color TextSoft = Color.FromArgb(217, 219, 224);
        public static readonly Color Muted = Color.FromArgb(150, 154, 165);
        public static readonly Color Subtle = Color.FromArgb(110, 115, 126);
        public static readonly Color Accent = Color.FromArgb(200, 203, 211);
        public static readonly Color AccentHover = Color.FromArgb(226, 228, 233);
        public static readonly Color Red = Color.FromArgb(213, 109, 114);
        public static readonly Color Button = Color.FromArgb(27, 29, 35);
        public static readonly Color ButtonBorder = Color.FromArgb(54, 57, 65);
        public static readonly Color ButtonHover = Color.FromArgb(36, 39, 47);
        public static readonly Color ProgressTrack = Color.FromArgb(36, 39, 47);

        public static GraphicsPath RoundedRect(RectangleF bounds, float radius)
        {
            GraphicsPath path = new GraphicsPath();
            float diameter = Math.Min(Math.Min(bounds.Width, bounds.Height), radius * 2f);
            if (diameter <= 0f)
            {
                path.AddRectangle(bounds);
                return path;
            }
            path.AddArc(bounds.X, bounds.Y, diameter, diameter, 180f, 90f);
            path.AddArc(bounds.Right - diameter, bounds.Y, diameter, diameter, 270f, 90f);
            path.AddArc(bounds.Right - diameter, bounds.Bottom - diameter, diameter, diameter, 0f, 90f);
            path.AddArc(bounds.X, bounds.Bottom - diameter, diameter, diameter, 90f, 90f);
            path.CloseFigure();
            return path;
        }
    }

    internal sealed class TitleStrip : Panel
    {
        public TitleStrip()
        {
            SetStyle(
                ControlStyles.UserPaint |
                ControlStyles.AllPaintingInWmPaint |
                ControlStyles.OptimizedDoubleBuffer |
                ControlStyles.ResizeRedraw,
                true);
            BackColor = Theme.TitleBar;
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            e.Graphics.Clear(Theme.TitleBar);
            using (Pen pen = new Pen(Theme.BorderSoft, 1f))
            {
                e.Graphics.DrawLine(pen, 0, Height - 1, Width, Height - 1);
            }
        }
    }

    internal sealed class BrandMark : Control
    {
        public BrandMark()
        {
            SetStyle(
                ControlStyles.UserPaint |
                ControlStyles.AllPaintingInWmPaint |
                ControlStyles.OptimizedDoubleBuffer |
                ControlStyles.ResizeRedraw,
                true);
            BackColor = Theme.TitleBar;
            Size = new Size(22, 22);
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            e.Graphics.Clear(Theme.TitleBar);
            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
            RectangleF rect = new RectangleF(0f, 0f, Width - 0.5f, Height - 0.5f);
            using (GraphicsPath path = Theme.RoundedRect(rect, 6f))
            using (SolidBrush fill = new SolidBrush(Color.FromArgb(223, 225, 230)))
            {
                e.Graphics.FillPath(fill, path);
            }
            using (Font font = new Font("Segoe UI", 13.5f, FontStyle.Bold, GraphicsUnit.Point))
            {
                TextRenderer.DrawText(
                    e.Graphics,
                    "B",
                    font,
                    ClientRectangle,
                    Color.FromArgb(23, 25, 30),
                    TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.NoPadding);
            }
        }
    }

    internal sealed class RoundedPanel : Panel
    {
        public float Radius = 14f;

        public RoundedPanel()
        {
            SetStyle(
                ControlStyles.UserPaint |
                ControlStyles.AllPaintingInWmPaint |
                ControlStyles.OptimizedDoubleBuffer |
                ControlStyles.ResizeRedraw,
                true);
            BackColor = Theme.Panel;
        }

        protected override void OnResize(EventArgs e)
        {
            base.OnResize(e);
            UpdateRegion();
        }

        protected override void OnHandleCreated(EventArgs e)
        {
            base.OnHandleCreated(e);
            UpdateRegion();
        }

        private void UpdateRegion()
        {
            if (Width <= 0 || Height <= 0)
            {
                return;
            }
            using (GraphicsPath path = Theme.RoundedRect(new RectangleF(0f, 0f, Width, Height), Radius))
            {
                Region old = Region;
                Region = new Region(path);
                if (old != null)
                {
                    old.Dispose();
                }
            }
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            base.OnPaint(e);
            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
            using (GraphicsPath path = Theme.RoundedRect(new RectangleF(1f, 1f, Width - 2f, Height - 2f), Radius))
            using (Pen pen = new Pen(Theme.Border, 1f))
            {
                e.Graphics.DrawPath(pen, path);
            }
        }
    }

    internal sealed class RoundedButton : Button
    {
        private bool primary;
        private bool hover;
        private bool pressed;

        public bool Primary
        {
            get { return primary; }
            set
            {
                primary = value;
                Invalidate();
            }
        }

        public RoundedButton()
        {
            SetStyle(
                ControlStyles.UserPaint |
                ControlStyles.AllPaintingInWmPaint |
                ControlStyles.OptimizedDoubleBuffer |
                ControlStyles.ResizeRedraw |
                ControlStyles.SupportsTransparentBackColor,
                true);
            FlatStyle = FlatStyle.Flat;
            FlatAppearance.BorderSize = 0;
            BackColor = Color.Transparent;
            ForeColor = Theme.TextSoft;
            Font = new Font("Segoe UI", 9f, FontStyle.Bold, GraphicsUnit.Point);
            Cursor = Cursors.Hand;
            Height = 36;
            TabStop = true;
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            e.Graphics.Clear(Parent != null ? Parent.BackColor : Theme.Background);
            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;

            Color fill;
            Color border;
            Color text;
            if (!Enabled)
            {
                fill = Color.FromArgb(26, 28, 33);
                border = Color.FromArgb(42, 45, 52);
                text = Color.FromArgb(91, 96, 106);
            }
            else if (primary)
            {
                fill = pressed
                    ? Color.FromArgb(215, 218, 224)
                    : (hover ? Color.White : Color.FromArgb(229, 231, 235));
                border = fill;
                text = Color.FromArgb(23, 25, 30);
            }
            else
            {
                fill = pressed
                    ? Color.FromArgb(44, 48, 56)
                    : (hover ? Theme.ButtonHover : Theme.Button);
                border = hover ? Color.FromArgb(104, 109, 120) : Theme.ButtonBorder;
                text = hover ? Theme.Text : Color.FromArgb(183, 187, 196);
            }

            RectangleF rect = new RectangleF(0.5f, 0.5f, Width - 1f, Height - 1f);
            using (GraphicsPath path = Theme.RoundedRect(rect, 9f))
            {
                using (SolidBrush brush = new SolidBrush(fill))
                {
                    e.Graphics.FillPath(brush, path);
                }
                using (Pen pen = new Pen(border, 1f))
                {
                    e.Graphics.DrawPath(pen, path);
                }
            }

            if (Focused)
            {
                using (GraphicsPath path = Theme.RoundedRect(
                    new RectangleF(1.5f, 1.5f, Width - 3f, Height - 3f),
                    8f))
                using (Pen pen = new Pen(Color.FromArgb(120, 203, 211), 1f))
                {
                    e.Graphics.DrawPath(pen, path);
                }
            }

            TextRenderer.DrawText(
                e.Graphics,
                Text,
                Font,
                ClientRectangle,
                text,
                TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.NoPadding);
        }

        protected override void OnMouseEnter(EventArgs e)
        {
            hover = true;
            base.OnMouseEnter(e);
            Invalidate();
        }

        protected override void OnMouseLeave(EventArgs e)
        {
            hover = false;
            pressed = false;
            base.OnMouseLeave(e);
            Invalidate();
        }

        protected override void OnMouseDown(MouseEventArgs mevent)
        {
            pressed = true;
            base.OnMouseDown(mevent);
            Invalidate();
        }

        protected override void OnMouseUp(MouseEventArgs mevent)
        {
            pressed = false;
            base.OnMouseUp(mevent);
            Invalidate();
        }

        protected override void OnEnabledChanged(EventArgs e)
        {
            base.OnEnabledChanged(e);
            Invalidate();
        }

        protected override void OnGotFocus(EventArgs e)
        {
            base.OnGotFocus(e);
            Invalidate();
        }

        protected override void OnLostFocus(EventArgs e)
        {
            base.OnLostFocus(e);
            Invalidate();
        }
    }

    internal sealed class WindowGlyphButton : Control
    {
        private readonly bool closeGlyph;
        private bool hover;
        private bool pressed;

        public WindowGlyphButton(bool closeGlyph)
        {
            this.closeGlyph = closeGlyph;
            SetStyle(
                ControlStyles.UserPaint |
                ControlStyles.AllPaintingInWmPaint |
                ControlStyles.OptimizedDoubleBuffer |
                ControlStyles.ResizeRedraw |
                ControlStyles.StandardClick |
                ControlStyles.StandardDoubleClick,
                true);
            BackColor = Theme.TitleBar;
            Size = new Size(42, 44);
            Cursor = Cursors.Hand;
            TabStop = false;
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            e.Graphics.Clear(Theme.TitleBar);
            if (hover)
            {
                using (SolidBrush brush = new SolidBrush(
                    pressed ? Color.FromArgb(38, 41, 48) : Color.FromArgb(43, 46, 53)))
                {
                    e.Graphics.FillRectangle(brush, ClientRectangle);
                }
            }

            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
            Color color = hover ? Theme.Text : Color.FromArgb(174, 178, 187);
            float centerX = Width / 2f;
            float centerY = Height / 2f;
            using (Pen pen = new Pen(color, 1.4f))
            {
                if (closeGlyph)
                {
                    e.Graphics.DrawLine(pen, centerX - 5f, centerY - 5f, centerX + 5f, centerY + 5f);
                    e.Graphics.DrawLine(pen, centerX + 5f, centerY - 5f, centerX - 5f, centerY + 5f);
                }
                else
                {
                    e.Graphics.DrawLine(pen, centerX - 6f, centerY, centerX + 6f, centerY);
                }
            }
        }

        protected override void OnMouseEnter(EventArgs e)
        {
            hover = true;
            base.OnMouseEnter(e);
            Invalidate();
        }

        protected override void OnMouseLeave(EventArgs e)
        {
            hover = false;
            pressed = false;
            base.OnMouseLeave(e);
            Invalidate();
        }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            pressed = true;
            base.OnMouseDown(e);
            Invalidate();
        }

        protected override void OnMouseUp(MouseEventArgs e)
        {
            pressed = false;
            base.OnMouseUp(e);
            Invalidate();
        }
    }

    internal sealed class AccentProgressBar : Control
    {
        private readonly Timer timer;
        private int targetValue;
        private float displayedValue;
        private bool indeterminate;
        private float phase;

        public AccentProgressBar()
        {
            SetStyle(
                ControlStyles.UserPaint |
                ControlStyles.AllPaintingInWmPaint |
                ControlStyles.OptimizedDoubleBuffer |
                ControlStyles.ResizeRedraw |
                ControlStyles.SupportsTransparentBackColor,
                true);
            BackColor = Color.Transparent;
            Height = 12;
            timer = new Timer();
            timer.Interval = 33;
            timer.Tick += delegate { Animate(); };
            timer.Start();
        }

        public int Value
        {
            get { return targetValue; }
            set
            {
                targetValue = Math.Max(0, Math.Min(100, value));
                Invalidate();
            }
        }

        public bool IsIndeterminate
        {
            get { return indeterminate; }
            set
            {
                indeterminate = value;
                phase = 0f;
                Invalidate();
            }
        }

        protected override void OnVisibleChanged(EventArgs e)
        {
            base.OnVisibleChanged(e);
            if (Visible)
            {
                timer.Start();
            }
            else
            {
                timer.Stop();
            }
        }

        private void Animate()
        {
            if (IsDisposed || !Visible || Width <= 0)
            {
                return;
            }

            if (indeterminate)
            {
                phase += 0.014f;
                if (phase > 1f)
                {
                    phase = 0f;
                }
                Invalidate();
                return;
            }

            float difference = targetValue - displayedValue;
            if (Math.Abs(difference) > 0.15f)
            {
                displayedValue += difference * 0.18f;
            }
            else if (displayedValue != targetValue)
            {
                displayedValue = targetValue;
            }

            phase += 0.010f;
            if (phase > 1f)
            {
                phase = 0f;
            }
            Invalidate();
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            e.Graphics.Clear(Parent != null ? Parent.BackColor : Theme.Panel);
            if (Width < 6 || Height < 6)
            {
                return;
            }

            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
            RectangleF trackRect = new RectangleF(0.5f, 0.5f, Width - 1f, Height - 1f);
            float radius = Height / 2f;

            using (GraphicsPath track = Theme.RoundedRect(trackRect, radius))
            {
                using (SolidBrush trackBrush = new SolidBrush(Theme.ProgressTrack))
                {
                    e.Graphics.FillPath(trackBrush, track);
                }

                float fillWidth;
                float fillX;
                if (indeterminate)
                {
                    fillWidth = Math.Max(42f, Width * 0.30f);
                    fillX = -fillWidth + (Width + fillWidth) * phase;
                }
                else
                {
                    fillWidth = (Width - 2f) * (Math.Max(0f, Math.Min(100f, displayedValue)) / 100f);
                    fillX = 1f;
                }

                if (fillWidth > 1f)
                {
                    GraphicsState state = e.Graphics.Save();
                    e.Graphics.SetClip(track);
                    RectangleF fillRect = new RectangleF(fillX, 1f, fillWidth, Height - 2f);
                    float fillRadius = (Height - 2f) / 2f;
                    using (GraphicsPath fillPath = Theme.RoundedRect(fillRect, fillRadius))
                    {
                        e.Graphics.SetClip(fillPath, CombineMode.Intersect);

                        using (LinearGradientBrush fill = new LinearGradientBrush(
                            new RectangleF(1f, 0f, Math.Max(2f, Width - 2f), Height),
                            Theme.Accent,
                            Theme.AccentHover,
                            LinearGradientMode.Horizontal))
                        {
                            e.Graphics.FillPath(fill, fillPath);
                        }

                        float shimmerX = -80f + (Width + 160f) * ((phase * 1.8f) % 1f);
                        ColorBlend blend = new ColorBlend(3);
                        blend.Colors = new[]
                        {
                            Color.FromArgb(0, 255, 255, 255),
                            Color.FromArgb(55, 255, 255, 255),
                            Color.FromArgb(0, 255, 255, 255)
                        };
                        blend.Positions = new[] { 0f, 0.5f, 1f };
                        using (LinearGradientBrush shimmer = new LinearGradientBrush(
                            new RectangleF(shimmerX, 0f, 80f, Height),
                            Color.Transparent,
                            Color.Transparent,
                            LinearGradientMode.Horizontal))
                        {
                            shimmer.InterpolationColors = blend;
                            e.Graphics.FillRectangle(shimmer, shimmerX, 1f, 80f, Height - 2f);
                        }

                        if (fillWidth > 5f)
                        {
                            float cap = Math.Min(fillRadius, fillWidth / 2f);
                            using (Pen highlight = new Pen(Color.FromArgb(75, 255, 255, 255), 1f))
                            {
                                e.Graphics.DrawLine(
                                    highlight,
                                    fillX + cap,
                                    1.5f,
                                    fillX + fillWidth - cap,
                                    1.5f);
                            }
                        }
                    }

                    e.Graphics.Restore(state);
                }

                using (Pen border = new Pen(Theme.Border, 1f))
                {
                    e.Graphics.DrawPath(border, track);
                }
            }
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                timer.Dispose();
            }
            base.Dispose(disposing);
        }
    }
}
