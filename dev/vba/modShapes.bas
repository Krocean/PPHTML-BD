' PPHTML-BD  https://github.com/Krocean/PPHTML-BD
' Copyright (c) 2026 Krocean and PPHTML-BD contributors. MIT License.

Option Explicit

' Windows only: in PowerPoint for Mac nothing here is compiled (see modInline).
#If Not Mac Then

' ---------------------------------------------------------------------------
'  Shapes from a description.
'
'  Turns a list of elements, written as JSON, into ordinary PowerPoint shapes on a slide: boxes, ellipses,
'  lines, text boxes, pictures and tables that can be edited like anything drawn by hand. Who writes the list:
'    - scripts\html2shapes.ps1: the page reader (assets\kit\kit-shapes.js) describes a live HTML page as the
'      browser laid it out, and this module rebuilds it (HTML -> PowerPoint);
'    - a page during the slide show: pptHtml.addShapes(...) adds elements to its own slide or to a new one;
'    - any automation: the macro InlineHtml_Shapes.
'
'  The description (references\shapes.md has every member):
'    { "w": 1280, "h": 720,                        size of the canvas the numbers below are measured on (CSS px)
'      "bg": "#0b1020",                            background of a slide that is made for it
'      "items": [
'        { "t": "rect", "x": 40, "y": 40, "w": 300, "h": 120, "fill": "#1e293b", "r": 12, "line": "#334155", "lw": 1 },
'        { "t": "text", "x": 64, "y": 60, "w": 252, "h": 40, "runs": [ { "s": "Hello", "f": "Arial", "z": 32, "b": 1, "c": "#ffffff" } ] },
'        { "t": "img",  "x": 400, "y": 40, "w": 320, "h": 180, "src": "data:image/png;base64,..." },
'        { "t": "line", "x1": 40, "y1": 200, "x2": 340, "y2": 200, "line": "#ffffff", "lw": 2 } ] }
'  Everything is placed inside an area of the slide (the whole slide unless the caller says otherwise) and
'  scaled so that the canvas fills that area. The shapes of one description are grouped.
'
'  The JSON reader is a small one of its own (objects and lists become Collections; no library, no reference).
' ---------------------------------------------------------------------------

Private Declare PtrSafe Function CryptStringToBinaryW Lib "crypt32" (ByVal pszString As LongPtr, ByVal cchString As Long, ByVal dwFlags As Long, ByVal pbBinary As LongPtr, ByRef pcbBinary As Long, ByVal pdwSkip As LongPtr, ByVal pdwFlags As LongPtr) As Long

Private Const OBJ_MARK As String = "{}"         ' member that tells an object from a list
Public Const SHAPES_MAX_PAGE As Long = 800      ' elements a page may add with one call (pptHtml.addShapes)
Public Const SHAPES_MAX As Long = 6000          ' elements of one description otherwise
Private Const MAX_DATA As Long = 24000000       ' characters of one picture (data: address)

' ---- JSON reader
Private mJ() As Byte            ' the text, two bytes per character
Private mJS As String           ' the same text
Private mJP As Long             ' where the reader is (bytes)
Private mJN As Long             ' length (bytes)
Private mJErr As String

' ---- one drawing
Private mK As Double            ' points per canvas pixel
Private mOX As Double, mOY As Double     ' where the canvas starts on the slide (points)
Private mFiles As Boolean       ' the description may name picture files (it comes from the caller of a macro, not from a page)
Private mBoxes As Long, mTexts As Long, mPics As Long, mLines As Long, mTables As Long, mSkipped As Long
Private mWhy As String          ' why the first element that was left out was left out
Private mTmp As Long
Private mCW As Double, mCH As Double     ' size of the canvas (px)
Private mVW As Double, mVH As Double     ' what the pictures of the page show (px): the canvas and its scroll bars
' The browser's own pictures of the page, for elements that are cut out of one ("src": "page" | "ground" | "peel" |
' "full", in this order): the file, that picture on the slide while a description is drawn (copies of it are
' cropped) and its size.
Private mPicFile(0 To 3) As String
Private mPicSrc(0 To 3) As Shape
Private mPicW(0 To 3) As Single, mPicH(0 To 3) As Single

' ------------------------------------------------------------------ JSON

' Reads a JSON text. Returns "" and the value (an object or a list, as a Collection), or what is wrong.
' An object is a Collection whose members are found by name (it also has the member "{}"); a list is a
' Collection without names. Numbers are Double, texts String, true / false Boolean, null is Null.
Public Function JsonRead(ByVal s As String, ByRef root As Collection) As String
    Dim v As Variant
    On Error GoTo Fail
    Set root = Nothing
    mJErr = ""
    If Len(s) < 2 Then
        JsonRead = "nothing to read"
        Exit Function
    End If
    mJS = s
    mJ = s
    mJN = LenB(s)
    mJP = 0
    JValue v, 0
    If Len(mJErr) = 0 Then
        JSkip
        If mJP < mJN Then mJErr = "text after the end at " & CStr(mJP \ 2 + 1)
    End If
    If Len(mJErr) = 0 Then
        If IsObject(v) Then
            Set root = v
        Else
            mJErr = "an object or a list was expected"
        End If
    End If
    JsonRead = mJErr
    Erase mJ
    mJS = ""
    Exit Function
Fail:
    JsonRead = "error " & Err.Number & " " & Err.Description
    Erase mJ
    mJS = ""
End Function

Private Sub JSkip()
    Dim c As Long
    Do While mJP < mJN
        If mJ(mJP + 1) <> 0 Then Exit Do
        c = mJ(mJP)
        If c = 32 Or c = 9 Or c = 10 Or c = 13 Then
            mJP = mJP + 2
        Else
            Exit Do
        End If
    Loop
End Sub

Private Function JIs(ByVal code As Long) As Boolean
    If mJP < mJN Then
        If mJ(mJP + 1) = 0 Then JIs = (mJ(mJP) = code)
    End If
End Function

Private Sub JValue(ByRef v As Variant, ByVal depth As Long)
    Dim c As Long, col As Collection, k As String, item As Variant, p0 As Long
    If Len(mJErr) > 0 Then Exit Sub
    If depth > 60 Then
        mJErr = "nested too deep"
        Exit Sub
    End If
    JSkip
    If mJP >= mJN Then
        mJErr = "the text ends too early"
        Exit Sub
    End If
    c = 0
    If mJ(mJP + 1) = 0 Then c = mJ(mJP)
    Select Case c
        Case 123    ' {
            Set col = New Collection
            col.Add True, OBJ_MARK
            mJP = mJP + 2
            JSkip
            If JIs(125) Then
                mJP = mJP + 2
            Else
                Do
                    JSkip
                    If Not JIs(34) Then
                        mJErr = "a name was expected at " & CStr(mJP \ 2 + 1)
                        Exit Sub
                    End If
                    k = JString()
                    If Len(mJErr) > 0 Then Exit Sub
                    If Len(k) = 0 Or k = OBJ_MARK Then k = "_"
                    JSkip
                    If Not JIs(58) Then
                        mJErr = "a colon was expected at " & CStr(mJP \ 2 + 1)
                        Exit Sub
                    End If
                    mJP = mJP + 2
                    item = Empty
                    JValue item, depth + 1
                    If Len(mJErr) > 0 Then Exit Sub
                    JAdd col, item, k
                    JSkip
                    If JIs(44) Then
                        mJP = mJP + 2
                    ElseIf JIs(125) Then
                        mJP = mJP + 2
                        Exit Do
                    Else
                        mJErr = "a comma or } was expected at " & CStr(mJP \ 2 + 1)
                        Exit Sub
                    End If
                Loop
            End If
            Set v = col
        Case 91     ' [
            Set col = New Collection
            mJP = mJP + 2
            JSkip
            If JIs(93) Then
                mJP = mJP + 2
            Else
                Do
                    item = Empty
                    JValue item, depth + 1
                    If Len(mJErr) > 0 Then Exit Sub
                    col.Add item
                    JSkip
                    If JIs(44) Then
                        mJP = mJP + 2
                    ElseIf JIs(93) Then
                        mJP = mJP + 2
                        Exit Do
                    Else
                        mJErr = "a comma or ] was expected at " & CStr(mJP \ 2 + 1)
                        Exit Sub
                    End If
                Loop
            End If
            Set v = col
        Case 34     ' "
            v = JString()
        Case 116    ' true
            If Mid$(mJS, mJP \ 2 + 1, 4) = "true" Then
                v = True
                mJP = mJP + 8
            Else
                mJErr = "unexpected text at " & CStr(mJP \ 2 + 1)
            End If
        Case 102    ' false
            If Mid$(mJS, mJP \ 2 + 1, 5) = "false" Then
                v = False
                mJP = mJP + 10
            Else
                mJErr = "unexpected text at " & CStr(mJP \ 2 + 1)
            End If
        Case 110    ' null
            If Mid$(mJS, mJP \ 2 + 1, 4) = "null" Then
                v = Null
                mJP = mJP + 8
            Else
                mJErr = "unexpected text at " & CStr(mJP \ 2 + 1)
            End If
        Case Else   ' a number
            p0 = mJP
            Do While mJP < mJN
                If mJ(mJP + 1) <> 0 Then Exit Do
                c = mJ(mJP)
                If (c >= 48 And c <= 57) Or c = 45 Or c = 43 Or c = 46 Or c = 101 Or c = 69 Then
                    mJP = mJP + 2
                Else
                    Exit Do
                End If
            Loop
            If mJP = p0 Then
                mJErr = "unexpected character at " & CStr(mJP \ 2 + 1)
                Exit Sub
            End If
            v = Val(Mid$(mJS, p0 \ 2 + 1, (mJP - p0) \ 2))
    End Select
End Sub

' (a name that is there twice: the first one counts. Names of a Collection do not tell upper from lower case.)
Private Sub JAdd(ByVal col As Collection, ByRef item As Variant, ByVal k As String)
    On Error Resume Next
    col.Add item, k
End Sub

Private Function JString() As String
    Dim p As Long, p0 As Long, c As Long, r As String, esc As Boolean
    p = mJP + 2
    p0 = p
    Do
        If p >= mJN Then
            mJErr = "a text does not end"
            Exit Function
        End If
        If mJ(p + 1) = 0 Then
            c = mJ(p)
            If c = 34 Then Exit Do
            If c = 92 Then
                r = r & Mid$(mJS, p0 \ 2 + 1, (p - p0) \ 2)
                p = p + 2
                If p >= mJN Then
                    mJErr = "a text does not end"
                    Exit Function
                End If
                Select Case mJ(p)
                    Case 110: r = r & vbLf
                    Case 114: r = r & vbCr
                    Case 116: r = r & vbTab
                    Case 98, 102
                    Case 117
                        If p + 10 > mJN Then
                            mJErr = "a text does not end"
                            Exit Function
                        End If
                        r = r & ChrW$(CLng("&H" & Mid$(mJS, p \ 2 + 2, 4)))
                        p = p + 8
                    Case Else: r = r & ChrW$(mJ(p))
                End Select
                p = p + 2
                p0 = p
                esc = True
            Else
                p = p + 2
            End If
        Else
            p = p + 2
        End If
    Loop
    If esc Then
        JString = r & Mid$(mJS, p0 \ 2 + 1, (p - p0) \ 2)
    Else
        JString = Mid$(mJS, p0 \ 2 + 1, (p - p0) \ 2)
    End If
    mJP = p + 2
End Function

' ---- members of an object, with a value for "not there"

Public Function JHas(ByVal o As Collection, ByVal k As String) As Boolean
    Dim v As Variant
    On Error GoTo None
    If o Is Nothing Then Exit Function
    If IsObject(o.Item(k)) Then
        Set v = o.Item(k)
    Else
        v = o.Item(k)
    End If
    JHas = True
None:
End Function

Public Function JNum(ByVal o As Collection, ByVal k As String, Optional ByVal def As Double = 0) As Double
    Dim v As Variant
    On Error GoTo None
    JNum = def
    If o Is Nothing Then Exit Function
    If IsObject(o.Item(k)) Then Exit Function
    v = o.Item(k)
    Select Case VarType(v)
        Case vbDouble, vbSingle, vbLong, vbInteger: JNum = CDbl(v)
        Case vbBoolean
            If v Then JNum = 1 Else JNum = 0
        Case vbString
            If Len(v) > 0 Then JNum = Val(v)
    End Select
None:
End Function

Public Function JStr(ByVal o As Collection, ByVal k As String, Optional ByVal def As String = "") As String
    Dim v As Variant
    On Error GoTo None
    JStr = def
    If o Is Nothing Then Exit Function
    If IsObject(o.Item(k)) Then Exit Function
    v = o.Item(k)
    Select Case VarType(v)
        Case vbString: JStr = v
        Case vbDouble, vbSingle, vbLong, vbInteger: JStr = Trim$(Str$(v))
        Case vbBoolean
            If v Then JStr = "true" Else JStr = "false"
    End Select
None:
End Function

Public Function JBool(ByVal o As Collection, ByVal k As String, Optional ByVal def As Boolean = False) As Boolean
    Dim v As Variant
    On Error GoTo None
    JBool = def
    If o Is Nothing Then Exit Function
    If IsObject(o.Item(k)) Then Exit Function
    v = o.Item(k)
    Select Case VarType(v)
        Case vbBoolean: JBool = v
        Case vbDouble, vbSingle, vbLong, vbInteger: JBool = (v <> 0)
        Case vbString: JBool = (v = "true" Or v = "1" Or v = "yes")
    End Select
None:
End Function

' An object or a list that is a member of o (Nothing when it is not there or is something else).
Public Function JCol(ByVal o As Collection, ByVal k As String) As Collection
    On Error GoTo None
    If o Is Nothing Then Exit Function
    If IsObject(o.Item(k)) Then Set JCol = o.Item(k)
None:
End Function

Private Function IsObj(ByVal o As Collection) As Boolean
    IsObj = JHas(o, OBJ_MARK)
End Function

' A number that is a member of a list (a text that holds a number counts too).
Public Function VNum(ByVal v As Variant) As Double
    On Error GoTo None
    Select Case VarType(v)
        Case vbDouble, vbSingle, vbLong, vbInteger: VNum = CDbl(v)
        Case vbBoolean
            If v Then VNum = 1
        Case vbString
            If Len(v) > 0 Then VNum = Val(v)
    End Select
None:
End Function

' "#rrggbb" or "#rgb" -> the RGB value PowerPoint takes; -1 when it is not a colour.
Public Function HexRgb(ByVal s As String) As Long
    Dim r As Long, g As Long, b As Long
    On Error GoTo Bad
    HexRgb = -1
    s = Trim$(s)
    If Left$(s, 1) = "#" Then s = Mid$(s, 2)
    If Len(s) = 3 Then s = Mid$(s, 1, 1) & Mid$(s, 1, 1) & Mid$(s, 2, 1) & Mid$(s, 2, 1) & Mid$(s, 3, 1) & Mid$(s, 3, 1)
    If Len(s) <> 6 Then Exit Function
    If s Like "*[!0-9A-Fa-f]*" Then Exit Function
    r = CLng("&H" & Mid$(s, 1, 2))
    g = CLng("&H" & Mid$(s, 3, 2))
    b = CLng("&H" & Mid$(s, 5, 2))
    HexRgb = RGB(r, g, b)
Bad:
End Function

' ------------------------------------------------------------------ entry points

' Adds the elements of a description to a slide of an open presentation.
'   presName   name or full name of the presentation ("" = the one in front)
'   slideNo    1.. = that slide; 0 = a new slide at the end; -N = a new slide after slide N
'   json       the description
'   aL, aT, aW, aH   the area of the slide the canvas fills, in points (nothing = the whole slide)
' Returns "ok slide=N shapes=N ..." or a line that starts with SHAPES- and says what is wrong.
Public Function InlineHtml_Shapes(ByVal presName As String, ByVal slideNo As Long, ByVal json As String, Optional ByVal aL As Single = 0, Optional ByVal aT As Single = 0, Optional ByVal aW As Single = 0, Optional ByVal aH As Single = 0) As String
    Dim pres As Presentation, spec As Collection, sld As Slide, why As String
    On Error GoTo Fail
    Set pres = ShapesPres(presName)
    If pres Is Nothing Then
        InlineHtml_Shapes = "SHAPES-NOPRES " & presName
        Exit Function
    End If
    why = JsonRead(json, spec)
    If Len(why) > 0 Then
        InlineHtml_Shapes = "SHAPES-JSON " & why
        Exit Function
    End If
    Set sld = ShapesSlide(pres, slideNo, JStr(spec, "bg"))
    If sld Is Nothing Then
        InlineHtml_Shapes = "SHAPES-NOSLIDE " & CStr(slideNo)
        Exit Function
    End If
    InlineHtml_Shapes = ShapesDraw(sld, spec, aL, aT, aW, aH, True, SHAPES_MAX)
    Exit Function
Fail:
    InlineHtml_Shapes = "SHAPES-ERR " & Err.Number & " " & Err.Description
End Function

' An open presentation by name or full name ("" = the active one).
Public Function ShapesPres(ByVal presName As String) As Presentation
    Dim p As Presentation
    On Error Resume Next
    If Len(presName) = 0 Then
        Set ShapesPres = ActivePresentation
        Exit Function
    End If
    For Each p In Presentations
        If StrComp(p.Name, presName, vbTextCompare) = 0 Or StrComp(p.FullName, presName, vbTextCompare) = 0 Then
            Set ShapesPres = p
            Exit Function
        End If
    Next p
End Function

' The slide a description goes to: 1.. = that slide, 0 = a new one at the end, -N = a new one after slide N.
' A new slide is blank; bg ("#rrggbb") is its background.
Public Function ShapesSlide(ByVal pres As Presentation, ByVal slideNo As Long, ByVal bg As String) As Slide
    Dim s As Slide, at As Long, i As Long, c As Long
    On Error GoTo Fail
    If slideNo >= 1 Then
        If slideNo <= pres.Slides.Count Then Set ShapesSlide = pres.Slides(slideNo)
        Exit Function
    End If
    at = pres.Slides.Count + 1
    If slideNo < 0 Then
        If -slideNo < pres.Slides.Count Then at = -slideNo + 1
    End If
    Set s = pres.Slides.Add(at, 12)
    For i = s.Shapes.Count To 1 Step -1
        s.Shapes(i).Delete
    Next i
    c = HexRgb(bg)
    If c >= 0 Then
        s.FollowMasterBackground = msoFalse
        s.Background.Fill.Visible = msoTrue
        s.Background.Fill.Solid
        s.Background.Fill.ForeColor.RGB = c
    End If
    Set ShapesSlide = s
    Exit Function
Fail:
End Function

' Draws a description on a slide.
'   aL, aT, aW, aH   area of the slide that the canvas of the description fills (aW <= 0: the whole slide)
'   allowFiles       False = the description was written by a page: its pictures must be data: addresses, never files
'   maxItems         elements that are drawn at most (the rest is counted as left out)
'   above            the new shapes are put right above this shape of the slide (Nothing = on top)
'   pagePic          pictures of the whole canvas (the browser's own pictures of the page), separated by | :
'                    the page without its text | only its background | the page without the content of the
'                    elements the page reader marked | the page as it is. Elements with "src": "page", "ground",
'                    "peel" or "full" are cut out of them. Named by the caller, never by a page
' Returns "ok slide=N shapes=N boxes=N texts=N pictures=N lines=N tables=N skipped=N" (+ " group=..." and
' " why=..." for the first element that was left out) or a line starting with SHAPES-.
Public Function ShapesDraw(ByVal sld As Slide, ByVal spec As Collection, ByVal aL As Single, ByVal aT As Single, ByVal aW As Single, ByVal aH As Single, ByVal allowFiles As Boolean, ByVal maxItems As Long, Optional ByVal above As Shape = Nothing, Optional ByVal pagePic As String = "") As String
    Dim items As Collection, it As Variant, w As Double, h As Double, first As Long, n As Long, i As Long
    Dim limit As Long, done As Long, idx() As Variant, grp As Shape, nm As String, guard As Long, r As String
    Dim whole As Boolean, itc As Collection, pf() As String, isRoot As Boolean
    On Error GoTo Fail
    If sld Is Nothing Or spec Is Nothing Then
        ShapesDraw = "SHAPES-NOTHING"
        Exit Function
    End If
    If IsObj(spec) Then
        Set items = JCol(spec, "items")
    Else
        Set items = spec
    End If
    If items Is Nothing Then
        ShapesDraw = "SHAPES-NOITEMS"
        Exit Function
    End If
    If aW <= 0 Or aH <= 0 Then
        aL = 0
        aT = 0
        aW = sld.Parent.PageSetup.SlideWidth
        aH = sld.Parent.PageSetup.SlideHeight
    End If
    whole = (Abs(aL) < 0.5 And Abs(aT) < 0.5 And Abs(aW - sld.Parent.PageSetup.SlideWidth) < 0.5 And Abs(aH - sld.Parent.PageSetup.SlideHeight) < 0.5)
    w = 0
    h = 0
    If IsObj(spec) Then
        w = JNum(spec, "w")
        h = JNum(spec, "h")
    End If
    If w <= 0 Then w = 1280
    If h <= 0 Then h = w * aH / aW
    mK = aW / w
    If h * mK > aH + 0.5 Then mK = aH / h
    mOX = aL + (aW - w * mK) / 2
    mOY = aT + (aH - h * mK) / 2
    mCW = w
    mCH = h
    mVW = 0
    mVH = 0
    If IsObj(spec) Then
        mVW = JNum(spec, "vw")
        mVH = JNum(spec, "vh")
    End If
    If mVW < w Then mVW = w
    If mVH < h Then mVH = h
    For i = 0 To 3
        mPicFile(i) = ""
        Set mPicSrc(i) = Nothing
    Next i
    If Len(pagePic) > 0 Then
        pf = Split(pagePic, "|")
        For i = 0 To UBound(pf)
            If i <= 3 And Len(pf(i)) > 0 Then
                If Len(Dir$(pf(i))) > 0 Then mPicFile(i) = pf(i)
            End If
        Next i
    End If
    mFiles = allowFiles
    mBoxes = 0
    mTexts = 0
    mPics = 0
    mLines = 0
    mTables = 0
    mSkipped = 0
    mWhy = ""
    limit = maxItems
    If limit < 1 Or limit > SHAPES_MAX Then limit = SHAPES_MAX
    first = sld.Shapes.Count
    On Error Resume Next
    Application.StartNewUndoEntry
    On Error GoTo Fail
    For Each it In items
        If done >= limit Then
            mSkipped = mSkipped + 1
            If Len(mWhy) = 0 Then mWhy = "more than " & CStr(limit) & " elements"
        ElseIf IsObject(it) Then
            Set itc = it
            ' the background of the page, when the description fills the slide: it becomes the background of the slide
            ' (VBA evaluates both sides of And, so the tests are nested)
            isRoot = False
            If whole And above Is Nothing Then
                If JBool(itc, "root") Then isRoot = RootFill(sld, itc)
            End If
            If Not isRoot Then DrawItem sld, itc
            done = done + 1
        End If
    Next it
    DropPics
    n = sld.Shapes.Count - first
    r = "ok slide=" & CStr(sld.SlideIndex) & " shapes=" & CStr(n) & " boxes=" & CStr(mBoxes) & " texts=" & CStr(mTexts) & " pictures=" & CStr(mPics) & " lines=" & CStr(mLines) & " tables=" & CStr(mTables) & " skipped=" & CStr(mSkipped)
    Set grp = Nothing
    If n >= 2 And (Not IsObj(spec) Or JBool(spec, "group", True)) Then
        ReDim idx(0 To n - 1)
        For i = 0 To n - 1
            idx(i) = first + 1 + i
        Next i
        On Error Resume Next
        Set grp = sld.Shapes.Range(idx).Group
        If Not grp Is Nothing Then
            nm = ""
            If IsObj(spec) Then nm = JStr(spec, "name")
            If Len(nm) = 0 Then nm = "htmlShapes"
            grp.Name = UniqueName(sld, Left$(nm, 60))
            r = r & " group=" & grp.Name
        End If
        On Error GoTo Fail
    ElseIf n = 1 Then
        Set grp = sld.Shapes(sld.Shapes.Count)
    End If
    If Not above Is Nothing And Not grp Is Nothing Then
        On Error Resume Next
        Do While grp.ZOrderPosition > above.ZOrderPosition + 1 And guard < 2000
            grp.ZOrder 3
            guard = guard + 1
        Loop
        On Error GoTo Fail
    End If
    sld.Parent.Saved = msoFalse
    If Len(mWhy) > 0 Then r = r & " why=" & Left$(mWhy, 160)
    ShapesDraw = r
    Exit Function
Fail:
    ShapesDraw = "SHAPES-ERR " & Err.Number & " " & Err.Description
    DropPics
End Function

Private Sub DropPics()
    Dim i As Long
    On Error Resume Next
    For i = 0 To 3
        If Not mPicSrc(i) Is Nothing Then mPicSrc(i).Delete
        Set mPicSrc(i) = Nothing
    Next i
End Sub

' The background of the page as the background of the slide: a colour, a gradient, or the picture of the
' background of the page. False = it could not be done (the element is drawn as a shape then).
Private Function RootFill(ByVal sld As Slide, ByVal it As Collection) As Boolean
    Dim t As String, k As Long
    On Error GoTo Fail
    t = LCase$(JStr(it, "t"))
    If t = "rect" Then
        If HexRgb(JStr(it, "fill")) < 0 And JCol(it, "grad") Is Nothing Then Exit Function
        sld.FollowMasterBackground = msoFalse
        ApplyFill sld.Background.Fill, it, sld.Parent.PageSetup.SlideWidth, sld.Parent.PageSetup.SlideHeight
        RootFill = True
    ElseIf t = "img" Then
        k = PicIndex(JStr(it, "src"))
        If k < 0 Then Exit Function
        If Len(mPicFile(k)) = 0 Then Exit Function
        sld.FollowMasterBackground = msoFalse
        sld.Background.Fill.UserPicture mPicFile(k)
        RootFill = True
    End If
    Exit Function
Fail:
End Function

Private Function PicIndex(ByVal src As String) As Long
    Select Case LCase$(src)
        Case "page": PicIndex = 0
        Case "ground": PicIndex = 1
        Case "peel": PicIndex = 2
        Case "full": PicIndex = 3
        Case Else: PicIndex = -1
    End Select
End Function

' What is on a slide, one line per shape (shapes of a group are listed after it, indented): name, kind, place,
' and for text the place of its first and last line as PowerPoint laid them out. For checks and for looking into a result.
Public Function InlineHtml_ShapesInfo(ByVal presName As String, ByVal slideNo As Long) As String
    Dim pres As Presentation, sld As Slide, shp As Shape, r As String, i As Long
    On Error GoTo Fail
    Set pres = ShapesPres(presName)
    If pres Is Nothing Then
        InlineHtml_ShapesInfo = "SHAPES-NOPRES " & presName
        Exit Function
    End If
    If slideNo < 1 Or slideNo > pres.Slides.Count Then
        InlineHtml_ShapesInfo = "SHAPES-NOSLIDE " & CStr(slideNo)
        Exit Function
    End If
    Set sld = pres.Slides(slideNo)
    r = "slide=" & CStr(slideNo) & " shapes=" & CStr(sld.Shapes.Count)
    For Each shp In sld.Shapes
        r = r & vbLf & InfoLine(shp, "")
        If shp.Type = 6 Then
            For i = 1 To shp.GroupItems.Count
                r = r & vbLf & InfoLine(shp.GroupItems(i), "  ")
            Next i
        End If
    Next shp
    InlineHtml_ShapesInfo = r
    Exit Function
Fail:
    InlineHtml_ShapesInfo = "SHAPES-ERR " & Err.Number & " " & Err.Description
End Function

Private Function N2(ByVal v As Double) As String
    N2 = Trim$(Str$(Round(v, 2)))
End Function

Private Function InfoLine(ByVal shp As Shape, ByVal pre As String) As String
    Dim r As String, tr As TextRange, n As Long
    On Error Resume Next
    r = pre & shp.Name & " type=" & CStr(shp.Type) & " at=" & N2(shp.Left) & "," & N2(shp.Top) & "," & N2(shp.Width) & "," & N2(shp.Height)
    If shp.Rotation <> 0 Then r = r & " rot=" & N2(shp.Rotation)
    If shp.HasTextFrame Then
        If shp.TextFrame.HasText Then
            Set tr = shp.TextFrame.TextRange
            n = tr.Lines.Count
            r = r & " lines=" & CStr(n) & " text=" & N2(tr.BoundLeft) & "," & N2(tr.BoundTop) & "," & N2(tr.BoundWidth) & "," & N2(tr.BoundHeight)
            r = r & " line1=" & N2(tr.Lines(1).BoundLeft) & "," & N2(tr.Lines(1).BoundTop) & "," & N2(tr.Lines(1).BoundWidth) & "," & N2(tr.Lines(1).BoundHeight)
            r = r & " char1=" & N2(tr.Characters(1, 1).BoundTop) & "," & N2(tr.Characters(1, 1).BoundHeight)
            r = r & " size=" & N2(tr.Characters(1, 1).Font.Size) & " font=" & tr.Characters(1, 1).Font.Name
            r = r & " [" & Left$(Replace(Replace(tr.Text, vbCr, "|"), Chr$(11), "/"), 40) & "]"
        End If
    End If
    InfoLine = r
End Function

Private Function UniqueName(ByVal sld As Slide, ByVal stem As String) As String
    Dim k As Long, nm As String, s As Shape, taken As Boolean
    nm = stem
    Do
        taken = False
        For Each s In sld.Shapes
            If StrComp(s.Name, nm, vbTextCompare) = 0 Then
                taken = True
                Exit For
            End If
        Next s
        If Not taken Then Exit Do
        k = k + 1
        nm = stem & " " & CStr(k + 1)
    Loop While k < 500
    UniqueName = nm
End Function

' ------------------------------------------------------------------ one element

Private Sub DrawItem(ByVal sld As Slide, ByVal it As Collection)
    Dim t As String, shp As Shape
    On Error GoTo Fail
    t = LCase$(JStr(it, "t"))
    Select Case t
        Case "rect", "box", "ellipse", "auto"
            Set shp = DrawBox(sld, it, t)
            If Not shp Is Nothing Then mBoxes = mBoxes + 1
        Case "text"
            Set shp = DrawText(sld, it)
            If Not shp Is Nothing Then mTexts = mTexts + 1
        Case "img", "image", "picture"
            Set shp = DrawPicture(sld, it)
            If Not shp Is Nothing Then mPics = mPics + 1
        Case "line"
            Set shp = DrawLine(sld, it)
            If Not shp Is Nothing Then mLines = mLines + 1
        Case "table"
            Set shp = DrawTable(sld, it)
            If Not shp Is Nothing Then mTables = mTables + 1
        Case Else
            Err.Raise 5, , "unknown kind of element: " & t
    End Select
    If shp Is Nothing Then
        mSkipped = mSkipped + 1
        If Len(mWhy) = 0 Then mWhy = t & ": nothing to draw"
    Else
        NameShape shp, it
    End If
    Exit Sub
Fail:
    mSkipped = mSkipped + 1
    If Len(mWhy) = 0 Then mWhy = t & ": " & Err.Description
End Sub

' Name in the selection pane and alternative text.
Private Sub NameShape(ByVal shp As Shape, ByVal it As Collection)
    Dim nm As String, alt As String
    On Error Resume Next
    nm = JStr(it, "name")
    If Len(nm) > 0 Then shp.Name = Left$(nm, 80)
    alt = JStr(it, "alt")
    If Len(alt) > 0 Then shp.AlternativeText = Left$(alt, 400)
End Sub

Private Function PX(ByVal it As Collection, ByVal k As String) As Single
    PX = CSng(mOX + JNum(it, k) * mK)
End Function

Private Function PY(ByVal it As Collection, ByVal k As String) As Single
    PY = CSng(mOY + JNum(it, k) * mK)
End Function

Private Function PL(ByVal it As Collection, ByVal k As String) As Single
    PL = CSng(JNum(it, k) * mK)
End Function

Private Function Opa(ByVal it As Collection, ByVal k As String) As Single
    Dim v As Double
    v = JNum(it, k, 1)
    If v < 0 Then v = 0
    If v > 1 Then v = 1
    Opa = CSng(v)
End Function

' A box, an ellipse or any other AutoShape ("auto" with "type": a number of MsoAutoShapeType).
Private Function DrawBox(ByVal sld As Slide, ByVal it As Collection, ByVal kind As String) As Shape
    Dim shp As Shape, x As Single, y As Single, w As Single, h As Single, lw As Single, tp As Long
    Dim a1 As Single, a2 As Single, hasLine As Boolean
    x = PX(it, "x")
    y = PY(it, "y")
    w = PL(it, "w")
    h = PL(it, "h")
    If w < 0.05 Or h < 0.05 Then Exit Function
    lw = PL(it, "lw")
    hasLine = (HexRgb(JStr(it, "line")) >= 0 And lw > 0)
    ' the outline of a PowerPoint shape is centred on its edge; the border of a box on a web page lies inside it
    If hasLine And JBool(it, "inside", True) Then
        If w > lw And h > lw Then
            x = x + lw / 2
            y = y + lw / 2
            w = w - lw
            h = h - lw
        End If
    End If
    If kind = "ellipse" Then
        tp = 9
    ElseIf kind = "auto" And JNum(it, "type") >= 1 Then
        tp = CLng(JNum(it, "type"))
    Else
        tp = CornerShape(it, w, h, a1, a2)
    End If
    Set shp = sld.Shapes.AddShape(tp, x, y, w, h)
    On Error Resume Next
    If tp = 5 Then
        shp.Adjustments(1) = a1
    ElseIf tp = 152 Or tp = 153 Then
        shp.Adjustments(1) = a1
        shp.Adjustments(2) = a2
    End If
    ApplyFill shp.Fill, it, w, h
    If hasLine Then
        ApplyLine shp, it, lw
    Else
        shp.Line.Visible = msoFalse
    End If
    ApplyShadow shp, it
    If JNum(it, "rot") <> 0 Then shp.Rotation = CSng(JNum(it, "rot"))
    If JHas(it, "s") Or JHas(it, "runs") Then
        FillText shp, it, True
    End If
    Set DrawBox = shp
End Function

' Corners: "r" (all four) or "rr": [top left, top right, bottom right, bottom left], in canvas px. Returns the
' kind of AutoShape that has them (1 plain, 5 rounded, 152 top and bottom differ, 153 the diagonals differ) and
' its adjustments. w, h: size of the shape in points.
Private Function CornerShape(ByVal it As Collection, ByVal w As Single, ByVal h As Single, ByRef a1 As Single, ByRef a2 As Single) As Long
    Dim rr As Collection, r1 As Double, r2 As Double, r3 As Double, r4 As Double, m As Double
    r1 = JNum(it, "r")
    r2 = r1
    r3 = r1
    r4 = r1
    Set rr = JCol(it, "rr")
    If Not rr Is Nothing Then
        If rr.Count >= 4 Then
            r1 = VNum(rr(1))
            r2 = VNum(rr(2))
            r3 = VNum(rr(3))
            r4 = VNum(rr(4))
        End If
    End If
    m = w
    If h < m Then m = h
    CornerShape = 1
    If r1 > 0.4 Or r2 > 0.4 Or r3 > 0.4 Or r4 > 0.4 Then
        If Near(r1, r2) And Near(r2, r3) And Near(r3, r4) Then
            CornerShape = 5
            a1 = Corner(r1, m)
        ElseIf Near(r1, r2) And Near(r3, r4) Then
            CornerShape = 152
            a1 = Corner(r1, m)
            a2 = Corner(r3, m)
        ElseIf Near(r1, r3) And Near(r2, r4) Then
            CornerShape = 153
            a1 = Corner(r1, m)
            a2 = Corner(r2, m)
        Else
            CornerShape = 5
            If r2 > r1 Then r1 = r2
            If r3 > r1 Then r1 = r3
            If r4 > r1 Then r1 = r4
            a1 = Corner(r1, m)
        End If
    End If
End Function

Private Function Near(ByVal a As Double, ByVal b As Double) As Boolean
    Near = (Abs(a - b) <= 0.6)
End Function

' Corner radius (canvas px) as the adjustment of a rounded shape: a share of its shorter side, at most one half.
Private Function Corner(ByVal r As Double, ByVal shortSide As Double) As Single
    Dim v As Double
    If shortSide <= 0 Then Exit Function
    v = r * mK / shortSide
    If v > 0.5 Then v = 0.5
    If v < 0 Then v = 0
    Corner = CSng(v)
End Function

' "fill": colour, "op": its opacity; or "grad": { "k": "l" (linear) | "r" (from the centre), "a": angle as in CSS,
' "s": [ [colour, position 0..1, opacity], ... ] }
' fl: the fill of a shape, of the background of a slide, or of letters (they are different classes: late bound)
Private Sub ApplyFill(ByVal fl As Object, ByVal it As Collection, ByVal w As Single, ByVal h As Single)
    Dim g As Collection, st As Collection, one As Variant, c As Long, n As Long, i As Long, c1 As Long, cEnd As Long
    Dim o1 As Double, oEnd As Double, pos As Double, ang As Double, stp As Collection, dx As Double, dy As Double, mid As Long
    On Error Resume Next
    Set g = JCol(it, "grad")
    If Not g Is Nothing Then Set st = JCol(g, "s")
    If Not st Is Nothing Then
        If st.Count < 2 Then Set st = Nothing
    End If
    If Not st Is Nothing Then
        n = st.Count
        Set stp = st(1)
        c1 = HexRgb(CStr(stp(1)))
        o1 = 1
        If stp.Count >= 3 Then o1 = VNum(stp(3))
        Set stp = st(n)
        cEnd = HexRgb(CStr(stp(1)))
        oEnd = 1
        If stp.Count >= 3 Then oEnd = VNum(stp(3))
        If c1 < 0 Or cEnd < 0 Then Set st = Nothing
    End If
    If Not st Is Nothing Then
        fl.Visible = msoTrue
        If JStr(g, "k") = "r" Then
            ' from the centre outwards, along the outline of the shape (round in an ellipse, square in a box)
            fl.TwoColorGradient 7, 1
            fl.ForeColor.RGB = c1
            fl.BackColor.RGB = cEnd
            fl.GradientStops(1).Transparency = CSng(1 - o1)
            fl.GradientStops(fl.GradientStops.Count).Transparency = CSng(1 - oEnd)
        Else
            fl.TwoColorGradient 1, 1
            fl.ForeColor.RGB = c1
            fl.BackColor.RGB = cEnd
            ' CSS: 0 = upwards, 90 = to the right, clockwise. PowerPoint: 0 = to the right, clockwise, and measured
            ' as if the shape were a square (the angle is stretched with the shape), so it is squeezed back here.
            ang = (JNum(g, "a", 180) - 90) * 3.14159265358979 / 180
            dx = Cos(ang) * w
            dy = Sin(ang) * h
            ang = Atan2(dy, dx) * 180 / 3.14159265358979
            Do While ang < 0
                ang = ang + 360
            Loop
            Do While ang >= 360
                ang = ang - 360
            Loop
            fl.GradientAngle = CSng(ang)
            fl.GradientStops(1).Transparency = CSng(1 - o1)
            fl.GradientStops(fl.GradientStops.Count).Transparency = CSng(1 - oEnd)
            For i = 1 To n
                Set stp = st(i)
                pos = 0
                If stp.Count >= 2 Then pos = VNum(stp(2))
                c = HexRgb(CStr(stp(1)))
                If c >= 0 And pos > 0.004 And pos < 0.996 Then
                    If stp.Count >= 3 Then
                        fl.GradientStops.Insert c, CSng(pos), CSng(1 - VNum(stp(3)))
                    Else
                        fl.GradientStops.Insert c, CSng(pos)
                    End If
                    mid = mid + 1
                End If
            Next i
            If mid = 0 Then
                ' Two colours and nothing between them: PowerPoint blends those brighter in the middle than a
                ' browser does. With stops in between it blends evenly, so the colours a browser shows at 1/4, 1/2
                ' and 3/4 are put there.
                For i = 1 To 3
                    fl.GradientStops.Insert MixRgb(c1, cEnd, i / 4), CSng(i / 4), CSng(1 - (o1 + (oEnd - o1) * i / 4))
                Next i
            End If
        End If
        Exit Sub
    End If
    c = HexRgb(JStr(it, "fill"))
    If c >= 0 Then
        fl.Visible = msoTrue
        fl.Solid
        fl.ForeColor.RGB = c
        fl.Transparency = 1 - Opa(it, "op")
    Else
        fl.Visible = msoFalse
    End If
End Sub

Private Function MixRgb(ByVal a As Long, ByVal b As Long, ByVal t As Double) As Long
    Dim r1 As Long, g1 As Long, b1 As Long
    r1 = a And &HFF
    g1 = (a \ 256) And &HFF
    b1 = (a \ 65536) And &HFF
    MixRgb = RGB(CLng(r1 + ((b And &HFF) - r1) * t), CLng(g1 + (((b \ 256) And &HFF) - g1) * t), CLng(b1 + (((b \ 65536) And &HFF) - b1) * t))
End Function

Private Function Atan2(ByVal y As Double, ByVal x As Double) As Double
    If Abs(x) < 0.000000001 Then
        If y >= 0 Then Atan2 = 1.5707963267949 Else Atan2 = -1.5707963267949
    ElseIf x > 0 Then
        Atan2 = Atn(y / x)
    ElseIf y >= 0 Then
        Atan2 = Atn(y / x) + 3.14159265358979
    Else
        Atan2 = Atn(y / x) - 3.14159265358979
    End If
End Function

' "line": colour, "lw": width, "lo": opacity, "dash": solid | dash | dot
Private Sub ApplyLine(ByVal shp As Shape, ByVal it As Collection, ByVal lw As Single)
    On Error Resume Next
    shp.Line.Visible = msoTrue
    shp.Line.ForeColor.RGB = HexRgb(JStr(it, "line"))
    If lw < 0.25 Then lw = 0.25
    shp.Line.Weight = lw
    shp.Line.Transparency = 1 - Opa(it, "lo")
    Select Case LCase$(JStr(it, "dash"))
        Case "dash", "dashed": shp.Line.DashStyle = 4
        Case "dot", "dotted": shp.Line.DashStyle = 3
        Case Else: shp.Line.DashStyle = 1
    End Select
End Sub

' "shadow": { "x": px, "y": px, "b": blur px, "c": colour, "o": opacity }
Private Sub ApplyShadow(ByVal shp As Shape, ByVal it As Collection)
    Dim s As Collection, c As Long
    On Error Resume Next
    Set s = JCol(it, "shadow")
    If s Is Nothing Then
        shp.Shadow.Visible = msoFalse
        Exit Sub
    End If
    c = HexRgb(JStr(s, "c", "#000000"))
    If c < 0 Then c = 0
    shp.Shadow.Visible = msoTrue
    shp.Shadow.Style = 2
    shp.Shadow.ForeColor.RGB = c
    shp.Shadow.Transparency = 1 - Opa(s, "o")
    shp.Shadow.Blur = CSng(JNum(s, "b") * mK)
    shp.Shadow.OffsetX = CSng(JNum(s, "x") * mK)
    shp.Shadow.OffsetY = CSng(JNum(s, "y") * mK)
    shp.Shadow.Size = 100
End Sub

' A straight line from x1, y1 to x2, y2. "arrow": end | start | both
Private Function DrawLine(ByVal sld As Slide, ByVal it As Collection) As Shape
    Dim shp As Shape, lw As Single
    Set shp = sld.Shapes.AddLine(PX(it, "x1"), PY(it, "y1"), PX(it, "x2"), PY(it, "y2"))
    lw = PL(it, "lw")
    If lw <= 0 Then lw = CSng(mK)
    If HexRgb(JStr(it, "line")) < 0 Then
        On Error Resume Next
        shp.Line.Weight = lw
    Else
        ApplyLine shp, it, lw
    End If
    On Error Resume Next
    Select Case LCase$(JStr(it, "arrow"))
        Case "end": shp.Line.EndArrowheadStyle = 2
        Case "start": shp.Line.BeginArrowheadStyle = 2
        Case "both"
            shp.Line.BeginArrowheadStyle = 2
            shp.Line.EndArrowheadStyle = 2
    End Select
    shp.Shadow.Visible = msoFalse
    Set DrawLine = shp
End Function

' A text box. The text is "s" (one look for all of it) or "runs": [ { "s", "f" font, "z" size px, "b", "i", "u",
' "k" (struck through), "c" colour, "o" opacity, "sp" letter spacing px, "sup", "sub", "href" }, ... ]; a member that
' a run does not have is taken from the element. "al": l | c | r | j, "va": t | m | b, "wrap": false = one line,
' "lh": line height px, "pad": inner margin px, "rot": degrees.
Private Function DrawText(ByVal sld As Slide, ByVal it As Collection) As Shape
    Dim shp As Shape, w As Single, h As Single
    w = PL(it, "w")
    h = PL(it, "h")
    If w < 1 Then w = 1
    If h < 1 Then h = 1
    If Len(AllText(it)) = 0 Then Exit Function
    Set shp = sld.Shapes.AddTextbox(1, PX(it, "x"), PY(it, "y"), w, h)
    FillText shp, it, False
    On Error Resume Next
    shp.Left = PX(it, "x")
    shp.Top = PY(it, "y")
    shp.Width = w
    shp.Height = h
    If JHas(it, "brk") Then KeepBreaks shp, it
    If JHas(it, "base") Then BaseText shp, it
    If JNum(it, "rot") <> 0 Then shp.Rotation = CSng(JNum(it, "rot"))
    Set DrawText = shp
End Function

' "brk": [ offsets ] - where the lines of a wrapped text began in the browser (0 = the first character). When
' PowerPoint breaks the text elsewhere (its letters are a little wider or narrower), the browser's breaks are
' written into the text as line breaks, so that it looks the same; otherwise the text stays free to wrap.
Private Sub KeepBreaks(ByVal shp As Shape, ByVal it As Collection)
    Dim brk As Collection, tr As TextRange, n As Long, i As Long, same As Boolean, p As Long, ch As String
    On Error Resume Next
    Set brk = JCol(it, "brk")
    If brk Is Nothing Then Exit Sub
    Set tr = shp.TextFrame.TextRange
    n = tr.Lines.Count
    same = (n = brk.Count + 1)
    If same Then
        For i = 1 To brk.Count
            If tr.Lines(i + 1).Start <> CLng(VNum(brk(i))) + 1 Then
                same = False
                Exit For
            End If
        Next i
    End If
    If Err.Number <> 0 Then
        Err.Clear
        same = False
    End If
    If same Then Exit Sub
    For i = brk.Count To 1 Step -1
        p = CLng(VNum(brk(i)))
        If p >= 1 And p < Len(tr.Text) Then
            ch = Mid$(tr.Text, p, 1)
            If ch = " " Then
                tr.Characters(p, 1).Text = Chr$(11)
            ElseIf ch <> vbCr And ch <> Chr$(11) Then
                tr.Characters(p, 1).InsertAfter Chr$(11)
            End If
        End If
    Next i
    shp.TextFrame.WordWrap = msoFalse
    shp.Left = PX(it, "x")
    shp.Width = PL(it, "w")
End Sub

' "base": y of the baseline of the first line, as the browser had it. The box is moved so that PowerPoint puts
' the baseline there. "bz": size of the largest letters of that line (px; without it "z"), "ar": the share of the
' height of the font that lies above the baseline (without it 0.81).
' Where PowerPoint puts a line (measured): a line is 1.2 x its size high and its baseline lies "ar" of that below
' its top; with a line spacing ("lh") that is larger, the line stands in the middle of it, with a smaller one at
' its bottom.
Private Sub BaseText(ByVal shp As Shape, ByVal it As Collection)
    Dim sz As Double, n As Double, lh As Double, ar As Double, off As Double, runs As Collection
    On Error Resume Next
    sz = JNum(it, "bz")
    If sz <= 0 Then sz = JNum(it, "z")
    If sz <= 0 Then
        Set runs = JCol(it, "runs")
        If Not runs Is Nothing Then
            If runs.Count >= 1 Then sz = JNum(runs(1), "z")
        End If
    End If
    If sz <= 0 Then Exit Sub
    sz = sz * mK
    ar = JNum(it, "ar", 0.81)
    If ar < 0.5 Or ar > 0.95 Then ar = 0.81
    n = 1.2 * sz
    lh = JNum(it, "lh") * mK
    If lh <= 0 Then lh = n
    If lh >= n Then
        off = (lh - n) / 2 + n * ar
    Else
        off = n * ar - (n - lh)
    End If
    shp.TextFrame.VerticalAnchor = 1
    shp.Top = CSng(PY(it, "base") - off)
End Sub

Private Function RunsOf(ByVal it As Collection) As Collection
    Dim runs As Collection
    Set runs = JCol(it, "runs")
    If runs Is Nothing Then
        Set runs = New Collection
        runs.Add it
    End If
    Set RunsOf = runs
End Function

Private Function RunText(ByVal rc As Collection) As String
    Dim s As String
    s = JStr(rc, "s")
    If Len(s) = 0 Then Exit Function
    s = Replace(s, vbCrLf, vbCr)
    s = Replace(s, vbLf, vbCr)
    s = Replace(s, vbNullChar, "")
    RunText = s
End Function

Private Function AllText(ByVal it As Collection) As String
    Dim r As Variant, full As String
    For Each r In RunsOf(it)
        If IsObject(r) Then full = full & RunText(r)
    Next r
    If Len(full) > 30000 Then full = Left$(full, 30000)
    AllText = full
End Function

' Puts the text of an element into a shape and gives every run its look. inBox: the shape is a box with a
' label (centred unless the element says otherwise), not a text box.
Private Sub FillText(ByVal shp As Shape, ByVal it As Collection, ByVal inBox As Boolean)
    Dim full As String, r As Variant, rc As Collection, pos As Long, n As Long, pad As Single, al As String, va As String
    On Error Resume Next
    full = AllText(it)
    If Len(full) = 0 Then Exit Sub
    With shp.TextFrame
        .AutoSize = 0
        .WordWrap = JBool(it, "wrap", True)
        pad = PL(it, "pad")
        .MarginLeft = pad
        .MarginRight = pad
        .MarginTop = pad
        .MarginBottom = pad
        va = LCase$(JStr(it, "va"))
        If Len(va) = 0 And inBox Then va = "m"
        Select Case Left$(va, 1)
            Case "m", "c": .VerticalAnchor = 3
            Case "b": .VerticalAnchor = 4
            Case Else: .VerticalAnchor = 1
        End Select
        .TextRange.Text = full
    End With
    pos = 1
    For Each r In RunsOf(it)
        If IsObject(r) Then
            Set rc = r
            n = Len(RunText(rc))
            If n > 0 And pos + n - 1 <= Len(full) Then
                FormatRun shp, pos, n, rc, it
                pos = pos + n
            End If
        End If
    Next r
    With shp.TextFrame.TextRange.ParagraphFormat
        al = LCase$(JStr(it, "al"))
        If Len(al) = 0 And inBox Then al = "c"
        Select Case Left$(al, 1)
            Case "c": .Alignment = 2
            Case "r": .Alignment = 3
            Case "j": .Alignment = 4
            Case Else: .Alignment = 1
        End Select
        .SpaceBefore = 0
        .SpaceAfter = 0
        If JNum(it, "lh") > 0 Then
            .LineRuleWithin = msoFalse
            .SpaceWithin = CSng(JNum(it, "lh") * mK)
        End If
    End With
End Sub

Private Function PlainLatin(ByVal t As String) As Boolean
    Dim i As Long, c As Long
    For i = 1 To Len(t)
        c = AscW(Mid$(t, i, 1)) And &HFFFF&
        If c >= &H1100 Then
            If c <= &H11FF Or (c >= &H2E80 And c <= &H9FFF) Or (c >= &HAC00 And c <= &HD7AF) Or (c >= &HF900 And c <= &HFAFF) Or (c >= &HFF00 And c <= &HFFEF) Then Exit Function
        End If
    Next i
    PlainLatin = True
End Function

Private Function Pick(ByVal rc As Collection, ByVal it As Collection, ByVal k As String) As Collection
    If JHas(rc, k) Then
        Set Pick = rc
    Else
        Set Pick = it
    End If
End Function

Private Sub FormatRun(ByVal shp As Shape, ByVal pos As Long, ByVal n As Long, ByVal rc As Collection, ByVal it As Collection)
    Dim f As String, z As Double, c As Long, o As Double, sp As Double, href As String
    On Error Resume Next
    With shp.TextFrame.TextRange.Characters(pos, n)
        f = JStr(Pick(rc, it, "f"), "f")
        If Len(f) > 0 Then
            .Font.Name = f
            .Font.NameFarEast = f
            .Font.NameAscii = f
            .Font.NameOther = f
        End If
        ' "fe": the font for Korean, Japanese and Chinese characters, when it is another one
        f = JStr(Pick(rc, it, "fe"), "fe")
        If Len(f) > 0 Then .Font.NameFarEast = f
        ' Quotation marks, dashes and the like belong to both worlds; in text marked as Korean PowerPoint takes
        ' them from the East Asian font. A run without Korean, Japanese or Chinese letters is marked as English,
        ' so that they come from its own font, as in the browser.
        If PlainLatin(.Text) Then .LanguageID = 1033
        z = JNum(Pick(rc, it, "z"), "z") * mK
        If z > 0 Then
            If z < 1 Then z = 1
            If z > 4000 Then z = 4000
            .Font.Size = CSng(z)
        End If
        .Font.Bold = JBool(Pick(rc, it, "b"), "b")
        .Font.Italic = JBool(Pick(rc, it, "i"), "i")
        .Font.Underline = JBool(Pick(rc, it, "u"), "u")
        If JBool(rc, "sup") Then .Font.Superscript = msoTrue
        If JBool(rc, "sub") Then .Font.Subscript = msoTrue
        href = JStr(rc, "href")
        If Len(href) > 0 Then
            If LCase$(Left$(href, 7)) = "http://" Or LCase$(Left$(href, 8)) = "https://" Or LCase$(Left$(href, 7)) = "mailto:" Then
                .ActionSettings(1).Hyperlink.Address = Left$(href, 2000)
            End If
        End If
        ' (after the link: a link takes the colour of the theme unless it is given one afterwards)
        c = HexRgb(JStr(Pick(rc, it, "c"), "c"))
        If c >= 0 Then .Font.Color.RGB = c
    End With
    ' "grad": a gradient in the letters; it lies over the whole text box
    If Not JCol(rc, "grad") Is Nothing Then ApplyFill shp.TextFrame2.TextRange.Characters(pos, n).Font.Fill, rc, shp.Width, shp.Height
    o = JNum(Pick(rc, it, "o"), "o", 1)
    sp = JNum(Pick(rc, it, "sp"), "sp") * mK
    If JBool(Pick(rc, it, "k"), "k") Or o < 0.995 Or Abs(sp) > 0.05 Then
        With shp.TextFrame2.TextRange.Characters(pos, n).Font
            If JBool(Pick(rc, it, "k"), "k") Then .Strike = 1
            If Abs(sp) > 0.05 Then .Spacing = CSng(sp)
            If o < 0.995 Then
                If o < 0 Then o = 0
                .Fill.Transparency = CSng(1 - o)
            End If
        End With
    End If
End Sub

' A picture: "src" is a data: address (base64); the caller of a macro may give "file" (a path) instead. "r" / "rr" round its
' corners, "oval": 1 makes it an ellipse.
Private Function DrawPicture(ByVal sld As Slide, ByVal it As Collection) As Shape
    Dim shp As Shape, f As String, tmp As Boolean, src As String, x As Single, y As Single, w As Single, h As Single, why As String
    Dim op As Single, tp As Long, a1 As Single, a2 As Single
    x = PX(it, "x")
    y = PY(it, "y")
    w = PL(it, "w")
    h = PL(it, "h")
    If w < 0.05 Or h < 0.05 Then Exit Function
    src = JStr(it, "src")
    If PicIndex(src) >= 0 Then
        Set DrawPicture = PagePiece(sld, it, x, y, w, h, PicIndex(src))
        Exit Function
    End If
    If LCase$(Left$(src, 5)) = "data:" Then
        f = DataToFile(src)
        tmp = True
    ElseIf mFiles Then
        f = JStr(it, "file")
    End If
    If Len(f) = 0 Then Err.Raise 5, , "no picture data (a data: address is needed)"
    If Len(Dir$(f)) = 0 Then Err.Raise 53, , "picture file not found"
    op = Opa(it, "op")
    If op < 0.995 Then
        ' a picture has no opacity of its own in PowerPoint; a box that is filled with the picture has
        On Error Resume Next
        Set shp = sld.Shapes.AddShape(1, x, y, w, h)
        shp.Fill.UserPicture f
        If Err.Number <> 0 Then
            Err.Clear
            shp.Delete
            Set shp = Nothing
        Else
            shp.Fill.Transparency = 1 - op
            shp.Line.Visible = msoFalse
            shp.Shadow.Visible = msoFalse
        End If
    End If
    On Error GoTo Fail
    If shp Is Nothing Then Set shp = sld.Shapes.AddPicture(f, msoFalse, msoTrue, x, y, w, h)
    On Error Resume Next
    If tmp Then Kill f
    shp.LockAspectRatio = msoFalse
    shp.Left = x
    shp.Top = y
    shp.Width = w
    shp.Height = h
    If JBool(it, "oval") Then
        shp.AutoShapeType = 9
    Else
        tp = CornerShape(it, w, h, a1, a2)
        If tp <> 1 Then
            shp.AutoShapeType = tp
            shp.Adjustments(1) = a1
            If tp <> 5 Then shp.Adjustments(2) = a2
        End If
    End If
    ApplyShadow shp, it
    If JNum(it, "rot") <> 0 Then shp.Rotation = CSng(JNum(it, "rot"))
    Set DrawPicture = shp
    Exit Function
Fail:
    why = Err.Description
    Resume Bad
Bad:
    On Error Resume Next
    If tmp Then Kill f
    On Error GoTo 0
    ' a picture PowerPoint does not take (some SVG): the same place, cut out of the picture of the page
    If Len(mPicFile(0)) > 0 Then
        Set DrawPicture = PagePiece(sld, it, x, y, w, h, 0)
        Exit Function
    End If
    Err.Raise 5, , "PowerPoint did not take the picture (" & why & ")"
End Function

' A piece of one of the browser's pictures of the page (k: 0 "page", 1 "ground", 2 "peel", 3 "full"): "crop": [x, y,
' w, h] in canvas px (without it: the place of the element itself). For what PowerPoint has no shape for - it
' looks exactly as in the browser.
Private Function PagePiece(ByVal sld As Slide, ByVal it As Collection, ByVal x As Single, ByVal y As Single, ByVal w As Single, ByVal h As Single, ByVal k As Long) As Shape
    Dim shp As Shape, cr As Collection, cx As Double, cy As Double, cw As Double, ch As Double, tp As Long, a1 As Single, a2 As Single
    If Len(mPicFile(k)) = 0 Then Err.Raise 5, , "there is no picture of the page to cut this out of"
    If mPicSrc(k) Is Nothing Then
        Set mPicSrc(k) = sld.Shapes.AddPicture(mPicFile(k), msoFalse, msoTrue, 0, 0)
        mPicSrc(k).LockAspectRatio = msoFalse
        ' PowerPoint fits a large picture to the slide, and cropping counts in the size the picture had before that
        mPicSrc(k).ScaleHeight 1, msoTrue
        mPicSrc(k).ScaleWidth 1, msoTrue
        mPicW(k) = mPicSrc(k).Width
        mPicH(k) = mPicSrc(k).Height
    End If
    cx = JNum(it, "x")
    cy = JNum(it, "y")
    cw = JNum(it, "w")
    ch = JNum(it, "h")
    Set cr = JCol(it, "crop")
    If Not cr Is Nothing Then
        If cr.Count >= 4 Then
            cx = VNum(cr(1))
            cy = VNum(cr(2))
            cw = VNum(cr(3))
            ch = VNum(cr(4))
        End If
    End If
    If cx < 0 Then
        cw = cw + cx
        cx = 0
    End If
    If cy < 0 Then
        ch = ch + cy
        cy = 0
    End If
    If cx + cw > mCW Then cw = mCW - cx
    If cy + ch > mCH Then ch = mCH - cy
    If cw < 0.5 Or ch < 0.5 Then Err.Raise 5, , "the piece lies outside the page"
    Set shp = mPicSrc(k).Duplicate(1)
    On Error Resume Next
    With shp.PictureFormat
        .CropLeft = CSng(cx / mVW * mPicW(k))
        .CropTop = CSng(cy / mVH * mPicH(k))
        .CropRight = CSng((1 - (cx + cw) / mVW) * mPicW(k))
        .CropBottom = CSng((1 - (cy + ch) / mVH) * mPicH(k))
    End With
    shp.LockAspectRatio = msoFalse
    shp.Left = x
    shp.Top = y
    shp.Width = w
    shp.Height = h
    ' "oval": 1 = the piece is an ellipse; "r" / "rr" round its corners; "shadow" as for a box
    If JBool(it, "oval") Then
        shp.AutoShapeType = 9
    Else
        tp = CornerShape(it, w, h, a1, a2)
        If tp <> 1 Then
            shp.AutoShapeType = tp
            shp.Adjustments(1) = a1
            If tp <> 5 Then shp.Adjustments(2) = a2
        End If
    End If
    ApplyShadow shp, it
    Set PagePiece = shp
End Function

' Writes the bytes of a data: address to a temp file and returns its path ("" when it cannot be read).
Private Function DataToFile(ByVal src As String) As String
    Dim p As Long, head As String, ext As String, cb As Long, b() As Byte, f As Integer, path As String, n As Long
    On Error GoTo Fail
    p = InStr(1, src, ",", vbBinaryCompare)
    If p < 6 Or p > 200 Then Exit Function
    If Len(src) > MAX_DATA Then Err.Raise 5, , "the picture is too large"
    head = LCase$(Left$(src, p - 1))
    If InStr(1, head, ";base64", vbBinaryCompare) = 0 Then Err.Raise 5, , "the picture data must be base64"
    If InStr(1, head, "image/png", vbBinaryCompare) > 0 Then
        ext = ".png"
    ElseIf InStr(1, head, "image/jpeg", vbBinaryCompare) > 0 Or InStr(1, head, "image/jpg", vbBinaryCompare) > 0 Then
        ext = ".jpg"
    ElseIf InStr(1, head, "image/gif", vbBinaryCompare) > 0 Then
        ext = ".gif"
    ElseIf InStr(1, head, "image/svg", vbBinaryCompare) > 0 Then
        ext = ".svg"
    ElseIf InStr(1, head, "image/bmp", vbBinaryCompare) > 0 Then
        ext = ".bmp"
    ElseIf InStr(1, head, "image/webp", vbBinaryCompare) > 0 Then
        ext = ".webp"
    Else
        Err.Raise 5, , "this kind of picture is not taken: " & Left$(head, 40)
    End If
    n = Len(src) - p
    If n < 4 Then Exit Function
    ' (1 = base64 without headers)
    If CryptStringToBinaryW(StrPtr(src) + CLngPtr(p) * 2, n, 1, 0, cb, 0, 0) = 0 Or cb < 8 Then Err.Raise 5, , "the picture data cannot be read"
    ReDim b(0 To cb - 1)
    If CryptStringToBinaryW(StrPtr(src) + CLngPtr(p) * 2, n, 1, VarPtr(b(0)), cb, 0, 0) = 0 Then Err.Raise 5, , "the picture data cannot be read"
    path = Environ$("TEMP")
    If Len(path) = 0 Then path = Environ$("TMP")
    If Len(path) = 0 Then path = CurDir$
    If Right$(path, 1) <> "\" Then path = path & "\"
    mTmp = mTmp + 1
    path = path & "ppthtml_s" & CStr(GetCurrentProcessId()) & "_" & CStr(mTmp) & ext
    If Len(Dir$(path)) > 0 Then Kill path
    f = FreeFile
    Open path For Binary Access Write As #f
    Put #f, , b
    Close #f
    DataToFile = path
    Exit Function
Fail:
    head = Err.Description
    Resume Bad
Bad:
    On Error Resume Next
    If f <> 0 Then Close #f
    On Error GoTo 0
    Err.Raise 5, , head
End Function

' A table. "cols": [ widths px ], "rows": [ heights px ], "cells": [ [ cell, ... ], ... ] (one list per row); a cell
' is null (covered by a cell that spans) or { text members as in a text element, "fill", "op", "pad": [t, r, b, l] px,
' "span": [rows, columns], "bt" / "br" / "bb" / "bl": [colour, width px] borders }.
Private Function DrawTable(ByVal sld As Slide, ByVal it As Collection) As Shape
    Dim shp As Shape, cols As Collection, rows As Collection, cells As Collection, rowc As Collection, cc As Collection
    Dim nr As Long, nc As Long, r As Long, c As Long, x As Single, y As Single, w As Single, h As Single, tb As Table
    Dim sp As Collection, v As Variant, pd As Collection, col As Long
    Set cols = JCol(it, "cols")
    Set rows = JCol(it, "rows")
    Set cells = JCol(it, "cells")
    If cols Is Nothing Or rows Is Nothing Or cells Is Nothing Then Err.Raise 5, , "a table needs cols, rows and cells"
    nr = rows.Count
    nc = cols.Count
    If nr < 1 Or nc < 1 Or nr > 75 Or nc > 60 Then Err.Raise 5, , "a table of this size is not drawn"
    x = PX(it, "x")
    y = PY(it, "y")
    w = PL(it, "w")
    h = PL(it, "h")
    Set shp = sld.Shapes.AddTable(nr, nc, x, y, w, h)
    Set tb = shp.Table
    On Error Resume Next
    ' no style of its own: every cell gets its look from the description
    tb.ApplyStyle "{2D5ABB26-0587-4C30-8999-92F81FD0307C}", False
    tb.FirstRow = False
    tb.HorizBanding = False
    For c = 1 To nc
        tb.Columns(c).Width = CSng(VNum(cols(c)) * mK)
    Next c
    For r = 1 To nr
        Set rowc = Nothing
        If r <= cells.Count Then Set rowc = cells(r)
        For c = 1 To nc
            Set cc = Nothing
            If Not rowc Is Nothing Then
                If c <= rowc.Count Then
                    If IsObject(rowc(c)) Then Set cc = rowc(c)
                End If
            End If
            With tb.Cell(r, c)
                .Shape.TextFrame.MarginLeft = 0
                .Shape.TextFrame.MarginRight = 0
                .Shape.TextFrame.MarginTop = 0
                .Shape.TextFrame.MarginBottom = 0
                .Shape.Fill.Visible = msoFalse
                .Borders(1).Visible = msoFalse
                .Borders(2).Visible = msoFalse
                .Borders(3).Visible = msoFalse
                .Borders(4).Visible = msoFalse
                .Shape.TextFrame.TextRange.Font.Size = 1
            End With
            If Not cc Is Nothing Then
                With tb.Cell(r, c)
                    col = HexRgb(JStr(cc, "fill"))
                    If col >= 0 Then
                        .Shape.Fill.Visible = msoTrue
                        .Shape.Fill.Solid
                        .Shape.Fill.ForeColor.RGB = col
                        .Shape.Fill.Transparency = 1 - Opa(cc, "op")
                    End If
                    If Len(AllText(cc)) > 0 Then FillText .Shape, cc, False
                    Set pd = JCol(cc, "pad")
                    If Not pd Is Nothing Then
                        If pd.Count >= 4 Then
                            .Shape.TextFrame.MarginTop = CSng(VNum(pd(1)) * mK)
                            .Shape.TextFrame.MarginRight = CSng(VNum(pd(2)) * mK)
                            .Shape.TextFrame.MarginBottom = CSng(VNum(pd(3)) * mK)
                            .Shape.TextFrame.MarginLeft = CSng(VNum(pd(4)) * mK)
                        End If
                    End If
                    CellBorder tb.Cell(r, c), 1, JCol(cc, "bt")
                    CellBorder tb.Cell(r, c), 2, JCol(cc, "bl")
                    CellBorder tb.Cell(r, c), 3, JCol(cc, "bb")
                    CellBorder tb.Cell(r, c), 4, JCol(cc, "br")
                End With
            End If
        Next c
    Next r
    For r = 1 To nr
        tb.Rows(r).Height = CSng(VNum(rows(r)) * mK)
    Next r
    ' cells that span several rows or columns
    For r = 1 To nr
        Set rowc = Nothing
        If r <= cells.Count Then Set rowc = cells(r)
        If Not rowc Is Nothing Then
            For c = 1 To nc
                If c <= rowc.Count Then
                    If IsObject(rowc(c)) Then
                        Set cc = rowc(c)
                        Set sp = JCol(cc, "span")
                        If Not sp Is Nothing Then
                            If sp.Count >= 2 Then
                                If (VNum(sp(1)) > 1 Or VNum(sp(2)) > 1) And r + VNum(sp(1)) - 1 <= nr And c + VNum(sp(2)) - 1 <= nc Then
                                    tb.Cell(r, c).Merge tb.Cell(r + CLng(VNum(sp(1))) - 1, c + CLng(VNum(sp(2))) - 1)
                                End If
                            End If
                        End If
                    End If
                End If
            Next c
        End If
    Next r
    shp.Left = x
    shp.Top = y
    Set DrawTable = shp
End Function

' One border of a table cell: [colour, width px] (1 top, 2 left, 3 bottom, 4 right).
Private Sub CellBorder(ByVal cl As Cell, ByVal side As Long, ByVal b As Collection)
    Dim c As Long, w As Single
    On Error Resume Next
    If b Is Nothing Then Exit Sub
    If b.Count < 2 Then Exit Sub
    c = HexRgb(CStr(b(1)))
    w = CSng(VNum(b(2)) * mK)
    If c < 0 Or w <= 0 Then Exit Sub
    If w < 0.25 Then w = 0.25
    With cl.Borders(side)
        .Visible = msoTrue
        .ForeColor.RGB = c
        .Weight = w
        .DashStyle = 1
    End With
End Sub

#End If
