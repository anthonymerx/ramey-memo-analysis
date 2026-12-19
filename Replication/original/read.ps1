param([string]$path="memo.jpg")
Add-Type -AssemblyName System.Drawing
function Get-LuminanceData($bitmap, $name) {
  $rect = [System.Drawing.Rectangle]::new(0,0,$bitmap.Width,$bitmap.Height)
  $d = $bitmap.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
  $v=[byte[]]::new($d.Stride*$d.Height)
  [System.Runtime.InteropServices.Marshal]::Copy($d.Scan0,$v,0,$v.Length)
  $bitmap.UnlockBits($d)
  [IO.File]::WriteAllBytes((Join-Path $PWD $name),$v)
  $v.Length
}
$photo = [System.Drawing.Bitmap]::new((Resolve-Path $path).Path)
$photo.Width
$photo.Height
Get-LuminanceData $photo "$path.raw"
$photo.Dispose()
foreach($face in 'Courier New','Consolas','Lucida Console','Arial','Times New Roman','Georgia') {
 foreach($weight in 'Regular','Bold') {
 $font = [Drawing.Font]::new($face,72,[System.Drawing.FontStyle]$weight,[Drawing.GraphicsUnit]::Pixel)
 if ($font.Name -ne $face) {continue}
 $chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,-"/?'
 $sheet = [Drawing.Bitmap]::new(112*$chars.Length,112)
 $g=[Drawing.Graphics]::FromImage($sheet)
 $g.Clear([Drawing.Color]::White)
 $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAlias
 for($j=0;$j -lt $chars.Length;$j++) {
   $g.DrawString([string]$chars[$j],$font,[Drawing.Brushes]::Black,([float](112*$j+13)),[float]6)
 }
 $g.Dispose()
 Get-LuminanceData $sheet "$face-$weight.font"
 $sheet.Dispose()
 $font.Dispose()
 }
}
