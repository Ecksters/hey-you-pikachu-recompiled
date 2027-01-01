# osVoiceStartReadData

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceStartReadData.html)

<div> <table> <tbody><tr> <td> <br/><br/> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td> </td> </tr>
</tbody></table>
<br/> <h2> osVoiceStartReadData </h2>
<b>Syntax</b><br/> <pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceStartReadData(OSVoiceHandle *hd); &#10;</pre>
<p> <b>Explanation</b> <br/> The osVoiceStartReadData() function is for starting recognition processing by the Voice Recognition System. </p>
<p> Before starting voice recognition processing with the osVoiceStartReadData() function, the Voice Recognition System must be initialized with the <a href="osVoiceInit.md">osVoiceInit()</a> function, the dictionary must be initialized with the osVoiceClearDictionary() function, and word registration must be performed with the <a href="osVoiceSetWord.md">osVoiceSetWord()</a> function.  Be absolutely sure to call the osVoiceStartReadData() function after calling these functions. </p>
<p> After calling the osVoiceStartReadData() function, recognition results can be obtained by calling the <a href="osVoiceGetReadData.md">osVoiceGetReadData()</a> function.  In addition, once voice recognition has been started, call the <a href="osVoiceStopReadData.md">osVoiceStopReadData()</a> function to forcibly stop recognition. </p>
<p> <b>hd</b> is the Voice Recognition System control structure. The Voice Recognition System must be initialized with the <a href="osVoiceInit.md">osVoiceInit()</a> function before the osVoiceStartReadData() function is called. </p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <b>See Also</b> <br/> <a href="osVoiceClearDictionary.md">osVoiceClearDictionary</a><br/> <a href="osVoiceControlGain.md">osVoiceControlGain</a><br/> <a href="osVoiceCountSyllables.md">osVoiceCountSyllables</a><br/> <a href="osVoiceGetReadData.md">osVoiceGetReadData</a><br/> <a href="osVoiceInit.md">osVoiceInit</a><br/> <a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a><br/><a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a><br/> <a href="osVoiceSetWord.md">osVoiceSetWord</a><br/> <a href="osVoiceStopReadData.md">osVoiceStopReadData</a><br/> </p>
<p> <br/> <table> <tbody><tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td><br/><br/> </td> </tr>
<tr> <td> <b>Nintendo<sup>®</sup> Confidential</b><br/><br/><b>Warning:</b> all information in this document is confidential and covered by a non-disclosure agreement. You are responsible for keeping this information confidential and protected. Nintendo will vigorously enforce this responsibility.<br/><br/> <b><br/> Copyright © 1998<br/> Nintendo of America Inc. All rights reserved<br/>Nintendo and N64 are registered trademarks of Nintendo<br/> Last updated March 1998 </b> </td> </tr>
</tbody></table>
</p>
</div>
