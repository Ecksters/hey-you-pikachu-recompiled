# osVoiceMaskDictionary

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceMaskDictionary.html)

<div> <table> <tbody><tr> <td> <br/><br/> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td> </td> </tr>
</tbody></table>
<br/> <h2> osVoiceMaskDictionary </h2>
<b>Syntax</b><br/> <pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceMaskDictionary(OSVoiceHandle *hd, u8 *maskpattern, int size); &#10;</pre>
<p> <b>Explanation</b> <br/> The osVoiceMaskDictionary() function is for masking words registered in the Voice Recognition System. </p>
<p> <b>hd</b> is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="osVoiceInit.md">osVoiceInit()</a> function before the osVoiceMaskDictionary() function is called. Specify the word mask pattern in maskpattern.  The mask data for all words are enumerated in maskpattern.  The number of bytes in maskpattern is specified in size. </p>
<p> In the mask data, one byte equals one word.  A zero (0) indicates to mask (do not recognize a word) and a one (1) indicates not to mask (recognize a word).  The word number (the number assigned the registered words in the order that they were registered) sequence in the mask data corresponds with the LSB to MSB sequence.  In other words,  bit 0 of the first byte corresponds with word No. 0, while bit 7 corresponds with word No. 7.  If the number of words is not a multiple of 8, put zeros (0) in the remaining most significant bits of the last byte of the mask data. </p>
<p> If the osVoiceMaskDictionary() function has not been called, all of the words are unmasked. </p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <b>See Also</b> <br/> <a href="https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osContInit.html">osContInit</a><br/> <a href="osVoiceCheckWord.md">osVoiceCheckWord</a><br/> <a href="osVoiceClearDictionary.md">osVoiceClearDictionary</a><br/> <a href="osVoiceControlGain.md">osVoiceControlGain</a><br/> <a href="osVoiceCountSyllables.md">osVoiceCountSyllables</a><br/> <a href="osVoiceGetReadData.md">osVoiceGetReadData</a><br/> <a href="osVoiceInit.md">osVoiceInit</a><br/><a href="osVoiceSetWord.md">osVoiceSetWord</a><br/> <a href="osVoiceStartReadData.md">osVoiceStartReadData</a><br/> <a href="osVoiceStopReadData.md">osVoiceStopReadData</a><br/> </p>
<p> <br/> <table> <tbody><tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td><br/><br/> </td> </tr>
<tr> <td> <b>Nintendo<sup>®</sup> Confidential</b><br/><br/><b>Warning:</b> all information in this document is confidential and covered by a non-disclosure agreement. You are responsible for keeping this information confidential and protected. Nintendo will vigorously enforce this responsibility.<br/><br/> <b><br/> Copyright © 1998<br/> Nintendo of America Inc. All rights reserved<br/>Nintendo and N64 are registered trademarks of Nintendo<br/> Last updated March 1998 </b> </td> </tr>
</tbody></table>
</p>
</div>
