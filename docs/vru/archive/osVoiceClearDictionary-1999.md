# osVoiceClearDictionary · 1999 revision

[Archive](README.md) · [Original page](https://jrra.zone/n64/doc/n64man/os/osVoiceClearDictionary.htm)

<div> osVoiceClearDictionary <b>osVoiceClearDictionary</b><b> (function)</b> <p><i>Initializes Voice Recognition System word registration dictionary</i></p>
<p> </p>
<h3>Syntax</h3>
<p></p>
<p> #include &lt;ultra64.h&gt;     /* <a href="https://jrra.zone/n64/doc/header/ultra64.htm">ultra64.h</a> */ </p>
<p> s32 osVoiceClearDictionary(OSVoiceHandle *hd, u8 words);<br/> </p>
<p> </p>
<h3>Description</h3>
<p></p>
<p> The <code>osVoiceClearDictionary</code> function initializes the registered word dictionary for the Voice Recognition System.  The dictionary is initialized so that the specified number of words can be registered in the dictionary.  Words cannot be registered with the <a href="osVoiceSetWord.md">osVoiceSetWord</a> before the dictionary is initialized with the <code>osVoiceClearDictionary</code> function. </p>
<p> hd is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="osVoiceInit.md">osVoiceInit</a> function before the <code>osVoiceClearDictionary</code> function is called.  The number of words to be registered is specified in words.  1-255 words can be registered in the dictionary. </p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> </p>
<blockquote> <p>Nothing is connected to the controller port.</p>
</blockquote> <p> <b>CONT_ERR_DEVICE</b> </p>
<blockquote> <p>Something other than the Voice Recognition System is connected to the controller port. </p>
</blockquote> <p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> </p>
<blockquote> <p>There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
</blockquote> <p> <b>CONT_ERR_CONTRFAIL</b> </p>
<blockquote> <p>There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
</blockquote> <p> <b>CONT_ERR_INVALID</b> </p>
<blockquote> <p>There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.</p>
</blockquote> <p> </p>
<h3>See also</h3>
<p><a href="osVoiceCheckWord.md">osVoiceCheckWord</a>, <a href="osVoiceControlGain.md">osVoiceControlGain</a>, <a href="osVoiceCountSyllables.md">osVoiceCountSyllables</a>, <a href="osVoiceGetReadData.md">osVoiceGetReadData</a>, <a href="osVoiceInit.md">osVoiceInit</a>, <a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a>, <a href="osVoiceSetWord.md">osVoiceSetWord</a>, <a href="osVoiceStartReadData.md">osVoiceStartReadData</a>, and <a href="osVoiceStopReadData.md">osVoiceStopReadData</a> </p>
<h3>Revision History</h3>
<p>1999/04/30  Changed Format</p>
<br/><br/> </div>
