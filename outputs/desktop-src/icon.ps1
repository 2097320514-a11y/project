Add-Type -AssemblyName System.Drawing
$b=New-Object Drawing.Bitmap 256,256
$c=[Drawing.Graphics]::FromImage($b)
$c.SmoothingMode='AntiAlias'
function Paint-Face([string]$hex,[int[]]$coords){
 $points=for($i=0;$i -lt $coords.Length;$i+=2){[Drawing.Point]::new($coords[$i],$coords[$i+1])}
 $brush=[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml('#'+$hex))
 $c.FillPolygon($brush,[Drawing.Point[]]$points)
 $brush.Dispose()
}
Paint-Face '25131A' @(128,0,243,64,243,192,128,256,13,192,13,64)
Paint-Face 'FFCE74' @(128,6,237,68,237,188,128,250,19,188,19,68)
Paint-Face '991E2C' @(126,16,42,66,98,67)
Paint-Face 'CD482B' @(134,18,158,66,216,66)
Paint-Face 'F07835' @(128,23,105,66,151,66)
Paint-Face '662335' @(27,78,27,173,89,78)
Paint-Face 'B23C29' @(229,78,167,78,229,173)
Paint-Face '471629' @(94,85,32,182,119,166)
Paint-Face '842230' @(162,85,137,166,224,182)
Paint-Face '411726' @(126,176,39,188,126,237)
Paint-Face '702132' @(133,176,217,188,133,237)
Paint-Face '281723' @(101,76,155,76,128,151)
$c.Dispose()
$stream=[IO.MemoryStream]::new()
$b.Save($stream,[Drawing.Imaging.ImageFormat]::Png)
$f=[IO.BinaryWriter]::new([IO.File]::Create((Join-Path $PWD 'ember.ico')))
$f.Write([byte[]]@(0,0,1,0,1,0,0,0,0,0,1,0,32,0))
$f.Write([int]$stream.Length);$f.Write([int]22);$f.Write($stream.ToArray());$f.Dispose();$b.Dispose()

