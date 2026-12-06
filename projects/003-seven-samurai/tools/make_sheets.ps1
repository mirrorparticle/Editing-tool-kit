# Builds contact sheets of the screenshots in the order they first appear on the
# "Samurai 1st reel Copy 01" timeline. Labels: timeline time (m:ss) + track.
param(
  [string]$Csv = "G:\Claude Projects\Seven Samurai\work\timeline_video.csv",
  [string]$Pics = "C:\Users\user\Pictures\Seven Samurai Screenshots",
  [string]$Out = "G:\Claude Projects\Seven Samurai\work\sheets",
  [int]$Cols = 8, [int]$Rows = 6, [int]$TW = 240, [int]$TH = 135
)
Add-Type -AssemblyName System.Drawing
New-Item -ItemType Directory -Force $Out | Out-Null
$clips = Import-Csv $Csv | Where-Object { $_.name -match '^vlcsnap' }
$first = @{}
foreach ($r in $clips) {
  $s = [double]$r.start
  if (-not $first.ContainsKey($r.name) -or $s -lt $first[$r.name].start) {
    $first[$r.name] = [pscustomobject]@{ name = $r.name; start = $s; track = $r.track }
  }
}
$list = $first.Values | Sort-Object start, track
$list | Export-Csv "$Out\..\pictures_in_order.csv" -NoTypeInformation -Encoding UTF8
$per = $Cols * $Rows; $labelH = 18
$font = New-Object System.Drawing.Font("Arial", 10, [System.Drawing.FontStyle]::Bold)
$n = 0
for ($p = 0; $p -lt $list.Count; $p += $per) {
  $n++
  $bmp = New-Object System.Drawing.Bitmap ($Cols * $TW), ($Rows * ($TH + $labelH))
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.Clear([System.Drawing.Color]::Black)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBilinear
  for ($i = 0; $i -lt $per -and ($p + $i) -lt $list.Count; $i++) {
    $it = $list[$p + $i]
    $x = ($i % $Cols) * $TW; $y = [math]::Floor($i / $Cols) * ($TH + $labelH)
    $path = Join-Path $Pics $it.name
    if (Test-Path $path) {
      $img = [System.Drawing.Image]::FromFile($path)
      $g.DrawImage($img, $x, $y + $labelH, $TW - 2, $TH - 2)
      $img.Dispose()
    }
    $t = [TimeSpan]::FromSeconds($it.start)
    $lbl = "{0}  {1:m\:ss}  {2}" -f ($p + $i + 1), $t, $it.track
    $g.DrawString($lbl, $font, [System.Drawing.Brushes]::Yellow, $x + 2, $y + 1)
  }
  $g.Dispose()
  $bmp.Save(("{0}\sheet_{1:00}.jpg" -f $Out, $n), [System.Drawing.Imaging.ImageFormat]::Jpeg)
  $bmp.Dispose()
}
"sheets: $n  pictures: $($list.Count)"
