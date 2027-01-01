# osVoiceControlGain

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceControlGain.html)

<div> <table> <tbody><tr> <td> <br/><br/> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td> </td> </tr>
</tbody></table>
<br/> <h2> osVoiceControlGain </h2>
<b>Syntax</b><br/> <pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceControlGain(OSVoiceHandle *hd, s32 analog, s32 digital);&#10;</pre>
<p> <b>Explanation</b> <br/> The osVoiceControlGain() function is for adjusting the gain of the input voice in the Voice Recognition System.  The strength of the input voice signal can be changed by adjusting the gain.  If the input voice is too strong, try decreasing the gain to decrease the voice level (normally, there is no particular need to change the gain). </p>
<p> <b>hd</b> is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="osVoiceInit.md">osVoiceInit()</a> function before the <a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary()</a> function is called. </p>
<p> <b>analog</b> is the analog gain of the transmission system.  The analog gain is for adjusting the strength of the voice signal which is input from the microphone.  The following values are available. </p>
<p> <table> <tbody><tr> <td><b>analog</b></td> <td><b>Transmission system analog gain</b></td></tr>
<tr> <td>0</td> <td>0 dB (default)</td></tr>
<tr> <td>1</td> <td>-3 dB</td></tr>
</tbody></table>
</p>
<p> <b>digital</b> is the digital gain of the transmission system.  The analog gain is for adjusting the strength of the digital signal converted from the analog voice signal.  The following values are available. </p>
<p> <table> <tbody><tr> <td><b>analog</b></td> <td><b>Transmission system digital gain</b></td></tr>
<tr> <td>0</td> <td>0 dB (default) </td></tr>
<tr> <td>1</td> <td>-0.4 dB</td></tr>
<tr> <td>2</td> <td>-0.8 dB</td></tr>
<tr> <td>3</td> <td>-1.2 dB</td></tr>
<tr> <td>4</td> <td>-1.6 dB</td></tr>
<tr> <td>5</td> <td>-2.0 dB</td></tr>
<tr> <td>6</td> <td>-2.4 dB</td></tr>
<tr> <td>7</td> <td>-2.8 dB</td></tr>
</tbody></table>
</p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <b>See Also</b> <br/> <a href="https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osContInit.html">osContInit</a><br/> <a href="osVoiceCheckWord.md">osVoiceCheckWord</a><br/> <a href="osVoiceClearDictionary.md">osVoiceClearDictionary</a><br/> <a href="osVoiceCountSyllables.md">osVoiceCountSyllables</a><br/> <a href="osVoiceGetReadData.md">osVoiceGetReadData</a><br/> <a href="osVoiceInit.md">osVoiceInit</a><br/> <a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a><br/><a href="osVoiceSetWord.md">osVoiceSetWord</a><br/> <a href="osVoiceStartReadData.md">osVoiceStartReadData</a><br/> <a href="osVoiceStopReadData.md">osVoiceStopReadData</a><br/> </p>
<p> <br/> <table> <tbody><tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td><br/><br/> </td> </tr>
<tr> <td> <b>Nintendo<sup>®</sup> Confidential</b><br/><br/><b>Warning:</b> all information in this document is confidential and covered by a non-disclosure agreement. You are responsible for keeping this information confidential and protected. Nintendo will vigorously enforce this responsibility.<br/><br/> <b><br/> Copyright © 1998<br/> Nintendo of America Inc. All rights reserved<br/>Nintendo and N64 are registered trademarks of Nintendo<br/> Last updated March 1998 </b> </td> </tr>
</tbody></table>
</p>
</div>
