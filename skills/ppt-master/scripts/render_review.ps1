# Render local PPTX files using the installed Windows PowerPoint engine.
param([string]$Deck, [string]$Destination)
$ErrorActionPreference = 'Stop'
$issues = [Collections.Generic.List[object]]::new()
function Add-Finding($kind,$item) {
    $issues.Add([ordered]@{slide=$page; shape=$item.Id; kind=$kind})
}
function Measure-Content($items) {
    foreach ($item in $items) {
        if ($item.Visible -eq 0) {continue}
        if ($item.Type -eq 6) { Measure-Content $item.GroupItems; continue }
        if ($item.HasTextFrame -ne -1 -or $item.TextFrame.HasText -ne -1) {continue}
        $range = $item.TextFrame.TextRange
        if (!$range.Text.Trim()) {continue}
        if ($range.Text.Contains([char]0xfffd)) {Add-Finding 'replacement-character' $item}
        if ($item.Rotation -ne 0) {continue}
        $l=$range.BoundLeft; $t=$range.BoundTop
        $r=$l+$range.BoundWidth; $b=$t+$range.BoundHeight
        if ($l -lt -2 -or $t -lt -2 -or $r -gt ($width+2) -or $b -gt ($height+2)) {
            Add-Finding 'outside-slide' $item
        }
        if ($range.BoundHeight -gt ($item.Height+3) -or $range.BoundWidth -gt ($item.Width+3)) {
            Add-Finding 'possible-overflow' $item
        }
        foreach ($box in $boxes) {
            if (([Math]::Min($r,$box.r)-[Math]::Max($l,$box.l)) -gt 4 -and
                ([Math]::Min($b,$box.b)-[Math]::Max($t,$box.t)) -gt 4) {
                Add-Finding "possible-overlap-with-$($box.id)" $item
            }
        }
        $boxes.Add(@{l=$l;t=$t;r=$r;b=$b;id=$item.Id})
        if ($range.Text -match '[\u3400-\u9fff]') {
            for ($i=1;$i -le $range.Lines().Count;$i++) {
                $line=$range.Lines($i,1).Text.Trim()
                if ($line -match '^[\u3001\u3002\uff0c\uff01\uff1f\uff09\u300b\uff1b\uff1a]' -or
                    ($i -gt 1 -and $line -match '^[\u3400-\u9fff]$')) {
                    Add-Finding 'cjk-line-break' $item; break
                }
            }
        }
    }
}
$app=New-Object -ComObject PowerPoint.Application
$old=$app.AutomationSecurity
try {
    $app.AutomationSecurity=3
    $doc=$app.Presentations.Open($Deck,-1,0,0)
    $width=$doc.PageSetup.SlideWidth; $height=$doc.PageSetup.SlideHeight
    foreach ($slide in $doc.Slides) {
        $page=$slide.SlideIndex
        $boxes=[Collections.Generic.List[object]]::new()
        $slide.Export((Join-Path $Destination ('slide-{0:D3}.png' -f $page)),'PNG',1600,[int](1600*$height/$width))
        Measure-Content $slide.Shapes
    }
    [IO.File]::WriteAllText((Join-Path $Destination 'layout.json'),(ConvertTo-Json -InputObject $issues.ToArray() -Depth 5))
} finally {
    try { if ($doc) { $doc.Close() } } finally {
        $app.AutomationSecurity=$old
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app)
    }
}
