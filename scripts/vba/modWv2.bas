' PPHTML-BD  https://github.com/Krocean/PPHTML-BD
' Copyright (c) 2026 Krocean and PPHTML-BD contributors. MIT License.

Option Explicit

' Windows only: in PowerPoint for Mac nothing here is compiled (see modInline).
#If Not Mac Then

' ---------------------------------------------------------------------------
'  Modern page engine for the slide show: Microsoft Edge WebView2.
'
'  WebView2 is the Chromium engine of Microsoft Edge as a component. Its runtime is part of Windows 11 and of
'  current Windows 10 / Office installations; Office itself brings the small loader (WebView2Loader.dll) next
'  to POWERPNT.EXE. This module talks to it directly: COM calls through the method tables (DispCallFunc) and
'  small hand-made callback objects, so nothing has to be installed or registered and no reference is needed.
'
'  One browser view per page, each a child window of a container window that the host puts over the slide.
'  A page talks to the host with window.chrome.webview.postMessage("command" + "\n" + argument); the host
'  answers with PostWebMessageAsString("show" | "hide").
'
'  Method numbers ("slots") are positions in the COM method tables of WebView2 (IUnknown takes 0 to 2). They
'  were read from Microsoft's own interop assembly and never change for a published interface.
' ---------------------------------------------------------------------------

#If Win64 Then
Private Const PTR As Long = 8
#Else
Private Const PTR As Long = 4
#End If

Private Declare PtrSafe Function CreateCoreWebView2EnvironmentWithOptions Lib "WebView2Loader.dll" (ByVal browserFolder As LongPtr, ByVal userDataFolder As LongPtr, ByVal options As LongPtr, ByVal handler As LongPtr) As Long
Private Declare PtrSafe Function LoadLibraryW Lib "kernel32" (ByVal lpFileName As LongPtr) As LongPtr
Private Declare PtrSafe Function GetProcAddress Lib "kernel32" (ByVal hModule As LongPtr, ByVal lpProcName As String) As LongPtr
Private Declare PtrSafe Function RegGetValueW Lib "advapi32" (ByVal hKey As LongPtr, ByVal lpSubKey As LongPtr, ByVal lpValue As LongPtr, ByVal dwFlags As Long, ByVal pdwType As LongPtr, ByVal pvData As LongPtr, ByRef pcbData As Long) As Long
Private Declare PtrSafe Function DispCallFunc Lib "oleaut32" (ByVal pvInstance As LongPtr, ByVal oVft As LongPtr, ByVal cc As Long, ByVal vtReturn As Integer, ByVal cActuals As Long, ByRef prgvt As Integer, ByRef prgpvarg As LongPtr, ByRef pvargResult As Variant) As Long
Private Declare PtrSafe Function CoTaskMemAlloc Lib "ole32" (ByVal cb As LongPtr) As LongPtr
Private Declare PtrSafe Sub CoTaskMemFree Lib "ole32" (ByVal pv As LongPtr)
Private Declare PtrSafe Sub CopyMemory Lib "kernel32" Alias "RtlMoveMemory" (ByVal dest As LongPtr, ByVal src As LongPtr, ByVal cb As LongPtr)
Private Declare PtrSafe Function lstrlenW Lib "kernel32" (ByVal psz As LongPtr) As Long
Private Declare PtrSafe Function SHCreateMemStream Lib "shlwapi" (ByVal pInit As LongPtr, ByVal cbInit As Long) As LongPtr
Private Declare PtrSafe Function CreateStreamOnHGlobal Lib "ole32" (ByVal hGlobal As LongPtr, ByVal fDeleteOnRelease As Long, ByRef ppstm As LongPtr) As Long
Private Declare PtrSafe Function GetHGlobalFromStream Lib "ole32" (ByVal pstm As LongPtr, ByRef phglobal As LongPtr) As Long
Private Declare PtrSafe Function GlobalLock Lib "kernel32" (ByVal hMem As LongPtr) As LongPtr
Private Declare PtrSafe Function GlobalUnlock Lib "kernel32" (ByVal hMem As LongPtr) As Long
Private Declare PtrSafe Function GlobalSize Lib "kernel32" (ByVal hMem As LongPtr) As LongPtr
Private Declare PtrSafe Function SetEnvironmentVariableW Lib "kernel32" (ByVal lpName As LongPtr, ByVal lpValue As LongPtr) As Long
Private Declare PtrSafe Function IIDFromString Lib "ole32" (ByVal lpsz As LongPtr, ByRef iid As GUID_T) As Long
Private Declare PtrSafe Function SetTimer Lib "user32" (ByVal hWnd As LongPtr, ByVal nIDEvent As LongPtr, ByVal uElapse As Long, ByVal lpTimerFunc As LongPtr) As LongPtr
Private Declare PtrSafe Function KillTimer Lib "user32" (ByVal hWnd As LongPtr, ByVal nIDEvent As LongPtr) As Long

' slots: environment
Private Const S_ENV_CREATECONTROLLER As Long = 3
Private Const S_ENV_CREATERESPONSE As Long = 4
' slots: controller
Private Const S_CTL_PUT_VISIBLE As Long = 4
Private Const S_CTL_PUT_BOUNDS As Long = 6
Private Const S_CTL_PUT_ZOOM As Long = 8
Private Const S_CTL_MOVEFOCUS As Long = 12
Private Const S_CTL_NOTIFYMOVED As Long = 23
Private Const S_CTL_CLOSE As Long = 24
Private Const S_CTL_GET_WEBVIEW As Long = 25
Private Const S_CTL2_PUT_BACKCOLOR As Long = 27
' slots: view
Private Const S_WV_GET_SETTINGS As Long = 3
Private Const S_WV_NAVIGATE As Long = 5
Private Const S_WV_EXECUTESCRIPT As Long = 29
Private Const S_WV_CAPTUREPREVIEW As Long = 30
Private Const S_WV_POSTSTRING As Long = 33
Private Const S_WV_ADD_MESSAGE As Long = 34
Private Const S_WV_CALLCDP As Long = 36
Private Const S_WV_ADD_RESOURCE As Long = 55
Private Const S_WV_ADD_FILTER As Long = 57
Private Const S_WV3_MAPHOST As Long = 71
' slots: settings (put_...)
Private Const S_SET_STATUSBAR As Long = 10
Private Const S_SET_DEVTOOLS As Long = 12
Private Const S_SET_CONTEXTMENUS As Long = 14
Private Const S_SET_ZOOMCONTROL As Long = 18
' slots: message arguments, stream
Private Const S_ARGS_TRYGETSTRING As Long = 5
Private Const S_RES_GET_REQUEST As Long = 3
Private Const S_RES_PUT_RESPONSE As Long = 5
Private Const S_REQ_GET_URI As Long = 3
Private Const S_STM_SEEK As Long = 5

Private mLoaderTried As Boolean, mLoaderOk As Boolean
Private mRunStart As LongPtr            ' start function of the WebView2 runtime, when it is started without the loader of Office (0 = with it)
Private mEnv As LongPtr                 ' ICoreWebView2Environment
Private mEnvDone As Boolean, mEnvHr As Long, mEnvFailed As Boolean
Private mWhy As String                  ' why the engine is not available (troubleshooting)
Private mVtEnv As LongPtr, mVtCtl As LongPtr, mVtMsg As LongPtr, mVtText As LongPtr, mVtSnap As LongPtr, mVtRes As LongPtr
Private mObjEnv As LongPtr
Private mN As Long                      ' pages
Private mCtl() As LongPtr               ' ICoreWebView2Controller per page
Private mWv() As LongPtr                ' ICoreWebView2 per page
Private mObjCtl() As LongPtr, mObjMsg() As LongPtr, mObjRes() As LongPtr
Private mServes() As Boolean            ' the view gets its files from this module (WvServe), not from a folder
Private mFiles() As Collection          ' per page: the files its view may ask for (key = name, item = the bytes)
Private mBase As String                 ' their address: https://<host>/
Private mCtlDone() As Boolean, mCtlHr() As Long
' Questions that wait for their answer (WvEval, WvCdp, WvSnap): see "questions and their answers" below.
Private Const ASK_MAX As Long = 8
Private mAskLast As Long                ' the number of the question that was asked last
Private mAskTop As Long                 ' questions that wait now: the entries 1 to mAskTop
Private mAskNo(1 To ASK_MAX) As Long, mAskDone(1 To ASK_MAX) As Boolean, mAskHr(1 To ASK_MAX) As Long, mAskText(1 To ASK_MAX) As String
Private mAskLate As Long                ' answers that came when their question no longer waited (they were dropped)
Private mSpare(0 To 31) As LongPtr, mSpareN As Long     ' callback objects whose answer has come: the next questions use them
' Messages of the pages wait here and are handed to the host from a timer. WebView2 calls its event handlers
' from inside its own message handling and does not allow a message loop to run in there; the host, however,
' may have to wait for a new view while it answers a message. So the handler only stores the message.
Private mQPage(0 To 255) As Long, mQCmd(0 To 255) As String, mQArg(0 To 255) As String
Private mQHead As Long, mQTail As Long  ' the queue holds the entries from mQHead up to, not including, mQTail
Private mTimer As LongPtr, mDraining As Boolean

' ------------------------------------------------------------------ small tools

Private Function FnPtr(ByVal p As LongPtr) As LongPtr
    FnPtr = p
End Function

' Calls method number "slot" of the COM object at pObj. Arguments must be typed: Long (CLng, 0&), LongPtr
' (pointers, StrPtr, VarPtr) or Double. Returns the HRESULT.
Private Function VCall(ByVal pObj As LongPtr, ByVal slot As Long, ParamArray a() As Variant) As Long
    Dim vt(0 To 9) As Integer, pv(0 To 9) As LongPtr, v(0 To 9) As Variant, r As Variant
    Dim i As Long, n As Long, hr As Long
    If pObj = 0 Then
        VCall = &H80004003
        Exit Function
    End If
    n = UBound(a) - LBound(a) + 1
    For i = 0 To n - 1
        v(i) = a(LBound(a) + i)
        vt(i) = VarType(v(i))
        pv(i) = VarPtr(v(i))
    Next i
    hr = DispCallFunc(pObj, CLngPtr(slot) * PTR, 4, vbLong, n, vt(0), pv(0), r)
    If hr <> 0 Then
        VCall = hr
    Else
        VCall = CLng(r)
    End If
End Function

Private Function PtrToStr(ByVal p As LongPtr) As String
    Dim n As Long
    If p = 0 Then Exit Function
    n = lstrlenW(p)
    If n <= 0 Then Exit Function
    PtrToStr = String$(n, vbNullChar)
    CopyMemory StrPtr(PtrToStr), p, CLngPtr(n) * 2
End Function

Private Function ElapsedSince(ByVal t0 As Single) As Single
    Dim el As Single
    el = Timer - t0
    If el < 0 Then el = el + 86400!
    ElapsedSince = el
End Function

' ------------------------------------------------------------------ callback objects
' A callback object is a block of two pointers: [method table][tag]. The method table holds IUnknown's three
' methods and Invoke. The objects live as long as the process (a few bytes each); those of the questions are
' used again once their answer has come.

Private Function MakeVtbl(ByVal pInvoke As LongPtr) As LongPtr
    Dim p As LongPtr, f(0 To 3) As LongPtr
    p = CoTaskMemAlloc(4 * PTR)
    f(0) = FnPtr(AddressOf WvQI)
    f(1) = FnPtr(AddressOf WvAddRef)
    f(2) = FnPtr(AddressOf WvRelease)
    f(3) = pInvoke
    CopyMemory p, VarPtr(f(0)), 4 * PTR
    MakeVtbl = p
End Function

Private Function MakeObj(ByVal vtbl As LongPtr, ByVal tag As Long) As LongPtr
    Dim p As LongPtr, d(0 To 1) As LongPtr
    p = CoTaskMemAlloc(2 * PTR)
    d(0) = vtbl
    d(1) = tag
    CopyMemory p, VarPtr(d(0)), 2 * PTR
    MakeObj = p
End Function

Private Function TagOf(ByVal this As LongPtr) As Long
    Dim t As LongPtr
    CopyMemory VarPtr(t), this + PTR, PTR
    TagOf = CLng(t)
End Function

' IUnknown of the callback objects. Only IUnknown and the handler interfaces are answered.
Private Function WvQI(ByVal this As LongPtr, ByVal riid As LongPtr, ByVal ppv As LongPtr) As Long
    Dim d(0 To 3) As Long, ok As Boolean, z As LongPtr
    On Error Resume Next
    If ppv = 0 Or riid = 0 Then
        WvQI = &H80004003
        Exit Function
    End If
    CopyMemory VarPtr(d(0)), riid, 16
    If d(0) = 0 And d(1) = 0 And d(2) = &HC0 And d(3) = &H46000000 Then ok = True
    Select Case d(0)
        Case &H4E8A3389, &H6C4819F3, &H57213F19, &H49511172, &H697E05E9, &H5C4889F0, &HAB00B74C: ok = True
    End Select
    If ok Then
        CopyMemory ppv, VarPtr(this), PTR
        WvQI = 0
    Else
        CopyMemory ppv, VarPtr(z), PTR
        WvQI = &H80004002
    End If
End Function

Private Function WvAddRef(ByVal this As LongPtr) As Long
    WvAddRef = 2
End Function

Private Function WvRelease(ByVal this As LongPtr) As Long
    WvRelease = 1
End Function

Private Function EnvDone(ByVal this As LongPtr, ByVal hr As Long, ByVal pEnv As LongPtr) As Long
    On Error Resume Next
    mEnvHr = hr
    If hr = 0 And pEnv <> 0 Then
        mEnv = pEnv
        VCall mEnv, 1
    End If
    mEnvDone = True
End Function

Private Function CtlDone(ByVal this As LongPtr, ByVal hr As Long, ByVal pCtl As LongPtr) As Long
    Dim i As Long, pw As LongPtr
    On Error Resume Next
    i = TagOf(this)
    If i < 1 Or i > mN Then Exit Function
    mCtlHr(i) = hr
    If hr = 0 And pCtl <> 0 Then
        mCtl(i) = pCtl
        VCall pCtl, 1
        VCall pCtl, S_CTL_GET_WEBVIEW, VarPtr(pw)
        mWv(i) = pw
    End If
    mCtlDone(i) = True
End Function

Private Function MsgIn(ByVal this As LongPtr, ByVal sender As LongPtr, ByVal args As LongPtr) As Long
    Dim i As Long, p As LongPtr, s As String, hr As Long, k As Long
    On Error Resume Next
    i = TagOf(this)
    hr = VCall(args, S_ARGS_TRYGETSTRING, VarPtr(p))
    If hr <> 0 Or p = 0 Then Exit Function
    s = PtrToStr(p)
    CoTaskMemFree p
    k = InStr(1, s, vbLf, vbBinaryCompare)
    If k > 0 Then
        Enqueue i, Left$(s, k - 1), Mid$(s, k + 1)
    Else
        Enqueue i, s, ""
    End If
End Function

' A view asks for a file of its page (https://<host>/<name>): it gets the bytes that WvKeep holds.
Private Function ResIn(ByVal this As LongPtr, ByVal sender As LongPtr, ByVal args As LongPtr) As Long
    Dim i As Long, k As Long, pReq As LongPtr, pUri As LongPtr, pStm As LongPtr, pRes As LongPtr
    Dim nm As String, why As String, head As String, code As Long, v As Variant, b() As Byte
    On Error Resume Next
    i = TagOf(this)
    If i < 1 Or i > mN Or mEnv = 0 Then Exit Function
    If VCall(args, S_RES_GET_REQUEST, VarPtr(pReq)) <> 0 Or pReq = 0 Then Exit Function
    If VCall(pReq, S_REQ_GET_URI, VarPtr(pUri)) = 0 And pUri <> 0 Then
        nm = PtrToStr(pUri)
        CoTaskMemFree pUri
    End If
    VCall pReq, 2
    If StrComp(Left$(nm, Len(mBase)), mBase, vbTextCompare) <> 0 Then Exit Function
    nm = Mid$(nm, Len(mBase) + 1)
    k = InStr(1, nm, "#", vbBinaryCompare)
    If k > 0 Then nm = Left$(nm, k - 1)
    k = InStr(1, nm, "?", vbBinaryCompare)
    If k > 0 Then nm = Left$(nm, k - 1)
    If Len(nm) > 0 Then
        If Not mFiles(i) Is Nothing Then v = mFiles(i).Item(nm)
    End If
    Err.Clear
    If IsArray(v) Then
        b = v
        pStm = SHCreateMemStream(VarPtr(b(0)), UBound(b) + 1)
    End If
    ' (no-store: the browser keeps no copy of the page in its profile)
    head = "Cache-Control: no-store"
    If pStm <> 0 Then
        code = 200
        why = "OK"
        If LCase$(Right$(nm, 4)) = ".png" Then
            head = "Content-Type: image/png" & vbCrLf & head
        Else
            head = "Content-Type: text/html; charset=utf-8" & vbCrLf & head
        End If
    Else
        ' nothing of that name: said here, so that the request does not go out to the network
        code = 404
        why = "Not Found"
    End If
    If VCall(mEnv, S_ENV_CREATERESPONSE, pStm, code, StrPtr(why), StrPtr(head), VarPtr(pRes)) = 0 And pRes <> 0 Then
        VCall args, S_RES_PUT_RESPONSE, pRes
        VCall pRes, 2
    End If
    If pStm <> 0 Then VCall pStm, 2
End Function

Private Sub Enqueue(ByVal page As Long, ByVal c As String, ByVal a As String)
    Dim nxt As Long, last As Long
    On Error Resume Next
    If c = "tick" And mQHead <> mQTail Then
        ' one waiting "tick" is enough
        last = (mQTail + 255) And 255
        If mQCmd(last) = "tick" Then Exit Sub
    End If
    nxt = (mQTail + 1) And 255
    If nxt = mQHead Then mQHead = (mQHead + 1) And 255
    mQPage(mQTail) = page
    mQCmd(mQTail) = c
    mQArg(mQTail) = a
    mQTail = nxt
    If mTimer = 0 And Not mDraining Then mTimer = SetTimer(0, 0, 1, FnPtr(AddressOf WvPumpProc))
End Sub

' Timer callback: hands the waiting messages to the host (modInline.InlineWvMsg), outside any WebView2 handler.
Private Sub WvPumpProc(ByVal hWnd As LongPtr, ByVal uMsg As Long, ByVal idEvent As LongPtr, ByVal dwTime As Long)
    Dim page As Long, c As String, a As String
    On Error Resume Next
    KillTimer 0, idEvent
    If idEvent = mTimer Then mTimer = 0
    If mDraining Then Exit Sub
    mDraining = True
    Do While mQHead <> mQTail
        page = mQPage(mQHead)
        c = mQCmd(mQHead)
        a = mQArg(mQHead)
        mQArg(mQHead) = ""
        mQHead = (mQHead + 1) And 255
        InlineWvMsg page, c, a
    Loop
    mDraining = False
End Sub

' ------------------------------------------------------------------ questions and their answers
' ExecuteScript, CallDevToolsProtocolMethod and CapturePreview answer later, by calling a callback object. A page
' that is busy (a script that runs for a long time) answers after the host has stopped waiting for it, and that
' late answer must never be taken for the answer to the next question, of the same page or of another one: every
' view calls back into this one module. So every question gets a number and a callback object of its own, which
' carries the number as its tag, and an answer is kept only while the question with that very number waits; any
' other answer is dropped. A question may be asked while another one waits (waiting runs the message loop), and
' the inner one is over first: the questions that wait are a stack.

' A question begins: its place among the questions that wait (0 = it cannot be asked), and in obj the callback
' object to hand to the engine with it. AskEnd has to follow, whatever becomes of the question.
Private Function AskBegin(ByVal vtbl As LongPtr, ByRef obj As LongPtr) As Long
    Dim d(0 To 1) As LongPtr
    If vtbl = 0 Or mAskTop >= ASK_MAX Then Exit Function
    If mAskLast >= &H7FFFFFF0 Then mAskLast = 0
    mAskLast = mAskLast + 1
    If mSpareN > 0 Then
        mSpareN = mSpareN - 1
        obj = mSpare(mSpareN)
        d(0) = vtbl
        d(1) = mAskLast
        CopyMemory obj, VarPtr(d(0)), 2 * PTR
    Else
        obj = MakeObj(vtbl, mAskLast)
    End If
    If obj = 0 Then Exit Function
    mAskTop = mAskTop + 1
    mAskNo(mAskTop) = mAskLast
    mAskDone(mAskTop) = False
    mAskHr(mAskTop) = 0
    mAskText(mAskTop) = ""
    AskBegin = mAskTop
End Function

' The question at place k is over, answered or not: an answer that comes for it from now on is dropped.
Private Sub AskEnd(ByVal k As Long)
    If k < 1 Or k > ASK_MAX Then Exit Sub
    mAskNo(k) = 0
    mAskText(k) = ""
    Do While mAskTop > 0
        If mAskNo(mAskTop) <> 0 Then Exit Do
        mAskTop = mAskTop - 1
    Loop
End Sub

' The engine calls a callback object of a question (it does so once): the place of that question among those
' that wait, or 0 when it no longer waits (a late answer). The object is free for a later question; its tag is
' emptied, so that a second call for it would find no question.
Private Function AskAnswered(ByVal this As LongPtr) As Long
    Dim no As Long, k As Long, z As LongPtr
    no = TagOf(this)
    If no = 0 Then Exit Function
    CopyMemory this + PTR, VarPtr(z), PTR
    If mSpareN <= UBound(mSpare) Then
        mSpare(mSpareN) = this
        mSpareN = mSpareN + 1
    End If
    For k = mAskTop To 1 Step -1
        If mAskNo(k) = no Then
            AskAnswered = k
            Exit Function
        End If
    Next k
    mAskLate = mAskLate + 1
End Function

' Answers that came after their question had stopped waiting, since PowerPoint read this code (troubleshooting).
Public Property Get WvLate() As Long
    WvLate = mAskLate
End Property

Private Function TextDone(ByVal this As LongPtr, ByVal hr As Long, ByVal pText As LongPtr) As Long
    Dim k As Long
    On Error Resume Next
    k = AskAnswered(this)
    If k = 0 Then Exit Function
    mAskHr(k) = hr
    If pText <> 0 Then mAskText(k) = PtrToStr(pText)
    mAskDone(k) = True
End Function

Private Function SnapDone(ByVal this As LongPtr, ByVal hr As Long) As Long
    Dim k As Long
    On Error Resume Next
    k = AskAnswered(this)
    If k = 0 Then Exit Function
    mAskHr(k) = hr
    mAskDone(k) = True
End Function

' ------------------------------------------------------------------ engine

Public Property Get WvWhy() As String
    WvWhy = mWhy
End Property

Private Function LoadLoader() As Boolean
    Dim c(0 To 3) As String, i As Long, pf As String
    If mLoaderTried Then
        LoadLoader = mLoaderOk
        Exit Function
    End If
    mLoaderTried = True
    On Error Resume Next
    ' next to POWERPNT.EXE (Office brings it), then the usual Office folders
    c(0) = Application.Path & "\WebView2Loader.dll"
    pf = Environ$("ProgramFiles")
    c(1) = pf & "\Microsoft Office\root\Office16\WebView2Loader.dll"
    c(2) = Environ$("ProgramFiles(x86)") & "\Microsoft Office\root\Office16\WebView2Loader.dll"
    c(3) = "WebView2Loader.dll"
    For i = 0 To 3
        If Len(c(i)) > 0 Then
            If LoadLibraryW(StrPtr(c(i))) <> 0 Then
                mLoaderOk = True
                Exit For
            End If
        End If
    Next i
    LoadLoader = mLoaderOk
End Function

' The loader (WebView2Loader.dll) comes with newer versions of Office only. Without it the runtime that Windows
' has is started directly: the loader does nothing else than look up its folder in the registry, load
' EmbeddedBrowserWebView.dll from there and call this function of it. 0 = there is no runtime on this PC.
Private Function RuntimeStart() As LongPtr
    Dim root As Variant, kind As Variant, kinds As Variant, folder As String, p As String, h As LongPtr
    On Error Resume Next
#If Win64 Then
    kinds = Array("x64", "arm64")
#Else
    kinds = Array("x86")
#End If
    ' installed for everybody (HKEY_LOCAL_MACHINE), then for this user (HKEY_CURRENT_USER)
    For Each root In Array(&H80000002, &H80000001)
        folder = RegText(CLngPtr(root), "SOFTWARE\Microsoft\EdgeUpdate\ClientState\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}", "EBWebView")
        If Len(folder) > 0 Then
            For Each kind In kinds
                p = folder & "\EBWebView\" & kind & "\EmbeddedBrowserWebView.dll"
                h = LoadLibraryW(StrPtr(p))
                If h <> 0 Then RuntimeStart = GetProcAddress(h, "CreateWebViewEnvironmentWithOptionsInternal")
                If RuntimeStart <> 0 Then Exit Function
            Next kind
        End If
    Next root
End Function

' A text value of the registry ("" = there is none). The 32-bit view: the installer of the runtime writes there.
Private Function RegText(ByVal root As LongPtr, ByVal key As String, ByVal nm As String) As String
    Dim buf As String, cb As Long
    On Error Resume Next
    buf = String$(1024, vbNullChar)
    cb = 2046
    ' 2 = text only, &H20000 = the 32-bit view
    If RegGetValueW(root, StrPtr(key), StrPtr(nm), &H20002, 0, StrPtr(buf), cb) <> 0 Then Exit Function
    RegText = Left$(buf, InStr(1, buf, vbNullChar, vbBinaryCompare) - 1)
End Function

' Asks for the engine with the browser profile udf (the answer comes to EnvDone). Returns the HRESULT.
Private Function AskEnv(ByVal udf As String) As Long
    Dim vt(0 To 4) As Integer, pv(0 To 4) As LongPtr, v(0 To 4) As Variant, r As Variant, i As Long, hr As Long
    If mRunStart = 0 Then
        AskEnv = CreateCoreWebView2EnvironmentWithOptions(0, StrPtr(udf), 0, mObjEnv)
        Exit Function
    End If
    v(0) = 1&               ' a browser of this profile that already runs is used
    v(1) = 0&               ' the installed runtime
    v(2) = StrPtr(udf)
    v(3) = CLngPtr(0)       ' no options
    v(4) = mObjEnv
    For i = 0 To 4
        vt(i) = VarType(v(i))
        pv(i) = VarPtr(v(i))
    Next i
    ' (no object: the address of the function itself)
    hr = DispCallFunc(0, mRunStart, 4, vbLong, 5, vt(0), pv(0), r)
    If hr = 0 Then hr = CLng(r)
    AskEnv = hr
End Function

Private Sub MakeFolders(ByVal path As String)
    Dim parts() As String, i As Long, p As String
    On Error Resume Next
    parts = Split(path, "\")
    p = parts(0)
    For i = 1 To UBound(parts)
        p = p & "\" & parts(i)
        If Len(Dir$(p, vbDirectory)) = 0 Then MkDir p
    Next i
End Sub

' Starts the engine (once). False when WebView2 cannot be used on this PC: WvWhy says why.
' direct: do not use the loader of Office even when it is there (tests).
Public Function WvStart(Optional ByVal direct As Boolean = False) As Boolean
    Dim udf As String, hr As Long, t0 As Single, extra As String, attempt As Long
    If mEnv <> 0 Then
        WvStart = True
        Exit Function
    End If
    If mEnvFailed Then Exit Function
    On Error GoTo Fail
    mRunStart = 0
    If Not direct Then direct = Not LoadLoader()
    If direct Then
        mRunStart = RuntimeStart()
        If mRunStart = 0 Then
            mWhy = "neither the WebView2 loader of Office nor the WebView2 runtime was found"
            mEnvFailed = True
            Exit Function
        End If
        LogIt "wv-runtime without the loader"
    End If
    If mVtEnv = 0 Then
        mVtEnv = MakeVtbl(FnPtr(AddressOf EnvDone))
        mVtCtl = MakeVtbl(FnPtr(AddressOf CtlDone))
        mVtMsg = MakeVtbl(FnPtr(AddressOf MsgIn))
        mVtText = MakeVtbl(FnPtr(AddressOf TextDone))
        mVtSnap = MakeVtbl(FnPtr(AddressOf SnapDone))
        mVtRes = MakeVtbl(FnPtr(AddressOf ResIn))
        mObjEnv = MakeObj(mVtEnv, 0)
    End If
    ' A browser profile of its own, never shared with the views Office itself opens (views that share a profile
    ' must be started the same way, or creating a view fails with 8007139F). PPTHTML_WV2_DATA names another
    ' folder: the build tool's hidden PowerPoint uses it, so that it never shares a profile with a visible one.
    udf = Environ$("PPTHTML_WV2_DATA")
    If Len(udf) = 0 Then
        udf = Environ$("LOCALAPPDATA")
        If Len(udf) = 0 Then udf = Environ$("TEMP")
        udf = udf & "\ppt-html\wv2"
    End If
    MakeFolders udf
    ' sound and video may start without a click, as in a presentation one expects
    extra = "--autoplay-policy=no-user-gesture-required"
    ' The build tool's hidden PowerPoint (the one with a profile of its own) draws in sRGB whatever the colour
    ' profile of the display, so that the pictures it takes of the pages have the colours the pages ask for
    ' (html2shapes.ps1 cuts pieces out of them and puts them next to shapes in those colours).
    If Len(Environ$("PPTHTML_WV2_DATA")) > 0 Then extra = extra & " --force-color-profile=srgb"
    For attempt = 1 To 4
        SetEnvironmentVariableW StrPtr("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"), StrPtr(extra)
        mEnvDone = False
        mEnvHr = 0
        hr = AskEnv(udf)
        SetEnvironmentVariableW StrPtr("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"), 0
        If hr = 0 Then
            t0 = Timer
            Do While Not mEnvDone And ElapsedSince(t0) < 20
                DoEvents
                Sleep 2
            Loop
        Else
            mEnvHr = hr
        End If
        If mEnv <> 0 Then Exit For
        ' 8007139F: a browser of this profile that was started another way (a presentation built by an earlier
        ' version) has not gone yet: it goes within a moment
        If mEnvHr <> &H8007139F Then Exit For
        t0 = Timer
        Do While ElapsedSince(t0) < 1.5
            DoEvents
            Sleep 20
        Loop
    Next attempt
    If mEnv = 0 Then
        If hr <> 0 Then
            mWhy = "the engine did not start (" & Hex$(hr) & ")"
        Else
            mWhy = "the engine did not answer (" & Hex$(mEnvHr) & ", done=" & BoolText(mEnvDone) & ")"
        End If
        mEnvFailed = True
        Exit Function
    End If
    WvStart = True
    Exit Function
Fail:
    mWhy = "the engine could not be called (" & Err.Number & " " & Err.Description & ")"
    mEnvFailed = True
End Function

' Room for n pages.
Public Sub WvSetup(ByVal n As Long)
    Dim i As Long
    mN = n
    ReDim mCtl(1 To n)
    ReDim mWv(1 To n)
    ReDim mObjCtl(1 To n)
    ReDim mObjMsg(1 To n)
    ReDim mObjRes(1 To n)
    ReDim mServes(1 To n)
    ReDim mFiles(1 To n)
    ReDim mCtlDone(1 To n)
    ReDim mCtlHr(1 To n)
    For i = 1 To n
        mObjCtl(i) = MakeObj(mVtCtl, i)
        mObjMsg(i) = MakeObj(mVtMsg, i)
        mObjRes(i) = MakeObj(mVtRes, i)
    Next i
End Sub

Public Function WvHas(ByVal i As Long) As Boolean
    If i >= 1 And i <= mN Then WvHas = (mWv(i) <> 0)
End Function

' Creates the browser view of page i as a child of hParent (invisible until WvVisible). bg = RGB of the page.
Public Function WvCreate(ByVal i As Long, ByVal hParent As LongPtr, ByVal bg As Long) As Boolean
    Dim hr As Long, t0 As Single, pSettings As LongPtr, tok(0 To 1) As Long, iid As GUID_T, p2 As LongPtr, argb As Long
    On Error GoTo Fail
    If i < 1 Or i > mN Or mEnv = 0 Then Exit Function
    If mWv(i) <> 0 Then
        WvCreate = True
        Exit Function
    End If
    mCtlDone(i) = False
    mCtlHr(i) = 0
    hr = VCall(mEnv, S_ENV_CREATECONTROLLER, hParent, mObjCtl(i))
    If hr <> 0 Then
        mWhy = "no view for page " & i & " (" & Hex$(hr) & ")"
        Exit Function
    End If
    t0 = Timer
    Do While Not mCtlDone(i) And ElapsedSince(t0) < 20
        DoEvents
        Sleep 2
    Loop
    If mWv(i) = 0 Then
        mWhy = "no view for page " & i & " (" & Hex$(mCtlHr(i)) & ", done=" & BoolText(mCtlDone(i)) & ")"
        Exit Function
    End If
    VCall mCtl(i), S_CTL_PUT_VISIBLE, 0&
    If VCall(mWv(i), S_WV_GET_SETTINGS, VarPtr(pSettings)) = 0 And pSettings <> 0 Then
        VCall pSettings, S_SET_STATUSBAR, 0&
        VCall pSettings, S_SET_CONTEXTMENUS, 0&
        VCall pSettings, S_SET_ZOOMCONTROL, 0&
        VCall pSettings, S_SET_DEVTOOLS, 0&
        VCall pSettings, 2
    End If
    ' the colour behind the page until it has drawn itself: the page's own background (alpha, red, green, blue)
    IIDFromString StrPtr("{C979903E-D4CA-4228-92EB-47EE3FA96EAB}"), iid
    If VCall(mCtl(i), 0, VarPtr(iid), VarPtr(p2)) = 0 And p2 <> 0 Then
        argb = &HFF Or ((bg And &HFF) * &H100&) Or (((bg \ &H100&) And &HFF) * &H10000) Or BlueHigh(bg)
        VCall p2, S_CTL2_PUT_BACKCOLOR, argb
        VCall p2, 2
    End If
    VCall mWv(i), S_WV_ADD_MESSAGE, mObjMsg(i), VarPtr(tok(0))
    WvCreate = True
    Exit Function
Fail:
    mWhy = "view " & i & " failed (" & Err.Number & " " & Err.Description & ")"
End Function

' The blue byte of an RGB value moved to the highest byte of a Long (without overflow).
Private Function BlueHigh(ByVal bg As Long) As Long
    Dim b As Long
    b = (bg \ &H10000) And &HFF
    If b >= &H80 Then
        BlueHigh = ((b - &H80) * &H1000000) Or &H80000000
    Else
        BlueHigh = b * &H1000000
    End If
End Function

' From now on view i gets the files of https://<host>/ from memory: the ones that WvKeep holds for it. Nothing has
' to be written to the disk for it. On a PC with document protection (DRM) a file that an Office program writes is
' encrypted on its way to the disk; the browser is another program and would read cipher text, so the page never
' started. There is no limit on the size (NavigateToString takes 2 MB, a page with its fonts inside is often
' larger) and the page keeps its https address. Call before WvGo. False = not possible here: use WvMapFolder.
Public Function WvServe(ByVal i As Long, ByVal host As String) As Boolean
    Dim tok(0 To 1) As Long, all As String
    On Error GoTo Fail
    If i < 1 Or i > mN Then Exit Function
    If mWv(i) = 0 Then Exit Function
    If Not mServes(i) Then
        mBase = "https://" & host & "/"
        all = mBase & "*"
        If VCall(mWv(i), S_WV_ADD_RESOURCE, mObjRes(i), VarPtr(tok(0))) <> 0 Then Exit Function
        If VCall(mWv(i), S_WV_ADD_FILTER, StrPtr(all), 0&) <> 0 Then Exit Function
        mServes(i) = True
    End If
    WvServe = True
Fail:
End Function

' Holds the file nm for view i until the view is closed (the same name again: the new bytes).
Public Sub WvKeep(ByVal i As Long, ByVal nm As String, ByRef b() As Byte)
    Dim v As Variant
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    If mFiles(i) Is Nothing Then Set mFiles(i) = New Collection
    mFiles(i).Remove nm
    Err.Clear
    v = b
    mFiles(i).Add v, nm
End Sub

' The folder whose files the pages may load ("https://<host>/file"). Call before WvGo. False = use file addresses.
' Only for a browser that WvServe cannot work with.
Public Function WvMapFolder(ByVal i As Long, ByVal host As String, ByVal folder As String) As Boolean
    Dim iid As GUID_T, p3 As LongPtr, hr As Long
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Function
    If mWv(i) = 0 Then Exit Function
    IIDFromString StrPtr("{A0D6DF20-3B92-416D-AA0C-437A9C727857}"), iid
    If VCall(mWv(i), 0, VarPtr(iid), VarPtr(p3)) <> 0 Or p3 = 0 Then Exit Function
    hr = VCall(p3, S_WV3_MAPHOST, StrPtr(host), StrPtr(folder), 1&)
    VCall p3, 2
    WvMapFolder = (hr = 0)
End Function

Public Sub WvGo(ByVal i As Long, ByVal url As String)
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    VCall mWv(i), S_WV_NAVIGATE, StrPtr(url)
End Sub

' Size of the view inside its parent, in pixels.
Public Sub WvSize(ByVal i As Long, ByVal w As Long, ByVal h As Long)
    Dim rc As RECT_T
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    If mCtl(i) = 0 Then Exit Sub
    rc.Left = 0: rc.Top = 0: rc.Right = w: rc.Bottom = h
#If Win64 Then
    VCall mCtl(i), S_CTL_PUT_BOUNDS, VarPtr(rc)
#Else
    VCall mCtl(i), S_CTL_PUT_BOUNDS, 0&, 0&, CLng(w), CLng(h)
#End If
End Sub

' The view at x (pixels) inside its parent, at full height. A place outside the parent: the page draws itself, nobody sees it.
Public Sub WvPlace(ByVal i As Long, ByVal x As Long, ByVal w As Long, ByVal h As Long)
    Dim rc As RECT_T
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    If mCtl(i) = 0 Then Exit Sub
    rc.Left = x: rc.Top = 0: rc.Right = x + w: rc.Bottom = h
#If Win64 Then
    VCall mCtl(i), S_CTL_PUT_BOUNDS, VarPtr(rc)
#Else
    VCall mCtl(i), S_CTL_PUT_BOUNDS, CLng(x), 0&, CLng(x + w), CLng(h)
#End If
End Sub

Public Sub WvMoved(ByVal i As Long)
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    If mCtl(i) <> 0 Then VCall mCtl(i), S_CTL_NOTIFYMOVED
End Sub

Public Sub WvZoom(ByVal i As Long, ByVal factor As Double)
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    If mCtl(i) <> 0 And factor > 0.05 And factor < 20 Then VCall mCtl(i), S_CTL_PUT_ZOOM, CDbl(factor)
End Sub

Public Sub WvVisible(ByVal i As Long, ByVal yes As Boolean)
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    If mCtl(i) <> 0 Then VCall mCtl(i), S_CTL_PUT_VISIBLE, CLng(IIf(yes, 1, 0))
End Sub

Public Sub WvFocus(ByVal i As Long)
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    If mCtl(i) <> 0 Then VCall mCtl(i), S_CTL_MOVEFOCUS, 0&
End Sub

Public Sub WvPost(ByVal i As Long, ByVal msg As String)
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    If mWv(i) <> 0 Then VCall mWv(i), S_WV_POSTSTRING, StrPtr(msg)
End Sub

' The browser lets the sound of a page out only after somebody has touched the page, unless it was started with
' --autoplay-policy=no-user-gesture-required. WvStart asks for that, but WebView2 does not listen to the environment
' of a program that runs as administrator: the show stayed silent there. A script that the host runs in a page counts
' as a touch, so every page gets one when it comes on the screen; the page hears of it by the event "ppttouch".
' Nobody waits for an answer.
Public Sub WvTouch(ByVal i As Long)
    Dim js As String, nobody As LongPtr
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    js = "try{window.dispatchEvent(new Event('ppttouch'))}catch(e){}"
    If mWv(i) <> 0 Then VCall mWv(i), S_WV_EXECUTESCRIPT, StrPtr(js), nobody
End Sub

' Runs JavaScript in page i and returns the value as JSON text ("" on failure). Waits up to secs: an answer
' that comes later is dropped, it is never the answer of a later call.
Public Function WvEval(ByVal i As Long, ByVal js As String, Optional ByVal secs As Single = 8) As String
    Dim t0 As Single, hr As Long, k As Long, obj As LongPtr
    On Error GoTo Fail
    If i < 1 Or i > mN Then Exit Function
    If mWv(i) = 0 Then Exit Function
    k = AskBegin(mVtText, obj)
    If k = 0 Then Exit Function
    hr = VCall(mWv(i), S_WV_EXECUTESCRIPT, StrPtr(js), obj)
    If hr = 0 Then
        t0 = Timer
        Do While Not mAskDone(k) And ElapsedSince(t0) < secs
            DoEvents
            Sleep 2
        Loop
        If mAskDone(k) And mAskHr(k) = 0 Then WvEval = mAskText(k)
    End If
    AskEnd k
    Exit Function
Fail:
    AskEnd k
End Function

' A command of the browser's developer protocol (the show test uses it for real mouse and key input).
Public Function WvCdp(ByVal i As Long, ByVal method As String, ByVal json As String, Optional ByVal secs As Single = 8) As String
    Dim t0 As Single, hr As Long, k As Long, obj As LongPtr
    On Error GoTo Fail
    If i < 1 Or i > mN Then Exit Function
    If mWv(i) = 0 Then Exit Function
    k = AskBegin(mVtText, obj)
    If k = 0 Then Exit Function
    hr = VCall(mWv(i), S_WV_CALLCDP, StrPtr(method), StrPtr(json), obj)
    If hr <> 0 Then
        WvCdp = "CDP-ERR " & Hex$(hr)
    Else
        t0 = Timer
        Do While Not mAskDone(k) And ElapsedSince(t0) < secs
            DoEvents
            Sleep 2
        Loop
        If mAskDone(k) And mAskHr(k) = 0 Then
            WvCdp = mAskText(k)
        Else
            WvCdp = "CDP-ERR " & Hex$(mAskHr(k))
        End If
    End If
    AskEnd k
    Exit Function
Fail:
    AskEnd k
End Function

' Draws page i, as it is now, into a PNG file. False when that did not work.
Public Function WvSnap(ByVal i As Long, ByVal file As String) As Boolean
    Dim pStm As LongPtr, hG As LongPtr, p As LongPtr, n As Long, b() As Byte, f As Integer
    Dim t0 As Single, hr As Long, pos As Currency, k As Long, obj As LongPtr, drawn As Boolean
    On Error GoTo Fail
    If i < 1 Or i > mN Then Exit Function
    If mWv(i) = 0 Then Exit Function
    If CreateStreamOnHGlobal(0, 1, pStm) <> 0 Or pStm = 0 Then Exit Function
    k = AskBegin(mVtSnap, obj)
    If k > 0 Then
        hr = VCall(mWv(i), S_WV_CAPTUREPREVIEW, 0&, pStm, obj)
        If hr = 0 Then
            t0 = Timer
            Do While Not mAskDone(k) And ElapsedSince(t0) < 12
                DoEvents
                Sleep 2
            Loop
            drawn = (mAskDone(k) And mAskHr(k) = 0)
        End If
        AskEnd k
        k = 0
    End If
    If drawn Then
        ' the end of the stream is how many bytes were written (2 = seek from the end)
#If Win64 Then
        VCall pStm, S_STM_SEEK, CLngLng(0), 2&, VarPtr(pos)
#Else
        VCall pStm, S_STM_SEEK, 0&, 0&, 2&, VarPtr(pos)
#End If
        n = CLng(pos * 10000@)
        If n > 100 And GetHGlobalFromStream(pStm, hG) = 0 Then
            If CLngPtr(n) <= GlobalSize(hG) Then
                p = GlobalLock(hG)
                If p <> 0 Then
                    ReDim b(0 To n - 1)
                    CopyMemory VarPtr(b(0)), p, CLngPtr(n)
                    GlobalUnlock hG
                    If Len(Dir$(file)) > 0 Then Kill file
                    f = FreeFile
                    Open file For Binary Access Write As #f
                    Put #f, , b
                    Close #f
                    WvSnap = True
                End If
            End If
        End If
    End If
    VCall pStm, 2
    Exit Function
Fail:
    On Error Resume Next
    AskEnd k
    Close #f
    If pStm <> 0 Then VCall pStm, 2
End Function

' Closes the view of page i.
Public Sub WvDrop(ByVal i As Long)
    On Error Resume Next
    If i < 1 Or i > mN Then Exit Sub
    If mCtl(i) <> 0 Then
        VCall mCtl(i), S_CTL_CLOSE
        VCall mCtl(i), 2
    End If
    If mWv(i) <> 0 Then VCall mWv(i), 2
    mCtl(i) = 0
    mWv(i) = 0
    mServes(i) = False
    Set mFiles(i) = Nothing
End Sub

' Closes every view and lets the engine go (it is started again by the next show).
Public Sub WvStop()
    Dim i As Long
    On Error Resume Next
    For i = 1 To mN
        WvDrop i
    Next i
    If mEnv <> 0 Then VCall mEnv, 2
    mEnv = 0
    mN = 0
    If mTimer <> 0 Then KillTimer 0, mTimer
    mTimer = 0
    mQHead = 0
    mQTail = 0
End Sub

#End If
