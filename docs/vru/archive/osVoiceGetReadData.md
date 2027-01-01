# osVoiceGetReadData

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceGetReadData.html)

<div> <table> <tbody><tr> <td> <br/><br/> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td> </td> </tr>
</tbody></table>
<br/> <h2> osVoiceGetReadData </h2>
<b>Syntax</b><br/> <pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceGetReadData(OSVoiceHandle *hd, OSVoiceData *result);&#10;</pre>
<p> <b>Explanation</b> <br/> The osVoiceGetReadData() function is for getting the recognition result from the Voice Recognition System.  hd is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="osVoiceInit.md">osVoiceInit()</a> function before the osVoiceGetReadData() function is called. </p>
<p> The recognition result is stored in result of the OSVoiceData structure.  The contents of the OSVoiceData structure are as follows. </p>
<pre>typedef struct {&#10;   u16  warning;		/* Warning */&#10;   u16  answer_num;	/* Candidate number (0~5) */&#10;   u16  voice_level;	/* Voice input level */&#10;   u16  voice_sn;	/* Relative voice level */&#10;   u16  voice_time;	/* Voice input time */&#10;   u16  answer[5];	/* Candidate word number */&#10;   u16  distance[5];	/* Distance value */&#10;} OSVoiceData;&#10;</pre>
<p> The warning member variable of the OSVoiceData structure is the warning which pertains to the recognition result.  The following bits are flagged when there is any problem with the recognition result. </p>
<p> <b>Table 7</b>  Bits Flagged When There is a Problem with the Recognition Result <br/> <table> <tbody><tr> <td><b>Warning Name</b></td> <td><b>Value</b></td> <td><b>Description</b></td> <td><b>Conditions</b></td></tr>
<tr> <td>VOICE_WARN_TOO_SMALL</td> <td>0x0400</td> <td>Voice level is too low</td> <td>100 &lt; Voice Level &lt; 150</td></tr>
<tr> <td>VOICE_WARN_TOO_LARGE</td> <td>0x0800</td> <td>Voice level is too high</td> <td>Voice Level &gt; 3500</td></tr>
<tr> <td>VOICE_WARN_NOT_FIT</td> <td>0x4000</td> <td>No words match recognition word</td> <td>No. 1 Candidate Distance Value &gt; 1600</td></tr>
<tr> <td>VOICE_WARN_TOO_NOISY</td> <td>0x8000</td> <td>Too much ambient noise</td> <td>Relative Voice Level is less than, or equal to 400</td></tr>
</tbody></table>
</p>
<p> The "answer_num" member variable is the number of valid candidates.  This is the number of words judged by the Voice Recognition System being valid as candidates.  It is a value from 0 to 5.  If this is 0, there are no valid candidates. </p>
<p> The "voice_level" member variable is the level of the input voice.  The greater the voice input, the larger this value is. </p>
<p> The "voice_sn" member variable is the relative level of the voice input to the noise input. </p>
<p> The voice_time member variable is the voice input time in ms units. </p>
<p> The "answer[]" member variable is the numbers of the words from the 1st candidate to the 5th candidate.  The word numbers are always output from the 1st candidate to the 5th candidate, but those which are deemed by the Voice Recognition System to be valid are numbered as candidates from the first to number of words in answer_num.  Normally, answer[] is a value 0 ~ 0x00ff, but if there are no suitable words, its value is 0x7fff. </p>
<p> The "distance[]" member variable is the distance value of the word from the 1st candidate to the 5th candidate.  The more similar the word, the smaller this value is. </p>
<p> Before calling the <a href="">osVoiceGetReadData()</a> function, voice recognition processing must be started with the <a href="osVoiceStartReadData.md">osVoiceStartReadData()</a> function. </p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_NOT_READY</b> <br/> Either no voice has been input, or results cannot be acquired for some reason, such as that processing is still underway, etc.  Wait for a moment then try calling this function again.  This error will occur if the status following execution of the osVoiceStartReadData() function is any of VOICE_STATUS_START, VOICE_STATUS_CANCEL, or VOICE_STATUS_BUSY. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <b>See Also</b> <br/> <a href="https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osContInit.html">osContInit</a><br/> <a href="osVoiceCheckWord.md">osVoiceCheckWord</a><br/> <a href="osVoiceClearDictionary.md">osVoiceClearDictionary</a><br/> <a href="osVoiceControlGain.md">osVoiceControlGain</a><br/> <a href="osVoiceCountSyllables.md">osVoiceCountSyllables</a><br/> <a href="osVoiceInit.md">osVoiceInit</a><br/> <a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a><br/><a href="osVoiceSetWord.md">osVoiceSetWord</a><br/> <a href="osVoiceStartReadData.md">osVoiceStartReadData</a><br/> <a href="osVoiceStopReadData.md">osVoiceStopReadData</a><br/> </p>
<p> <br/> <table> <tbody><tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td><br/><br/> </td> </tr>
<tr> <td> <b>Nintendo<sup>®</sup> Confidential</b><br/><br/><b>Warning:</b> all information in this document is confidential and covered by a non-disclosure agreement. You are responsible for keeping this information confidential and protected. Nintendo will vigorously enforce this responsibility.<br/><br/> <b><br/> Copyright © 1998<br/> Nintendo of America Inc. All rights reserved<br/>Nintendo and N64 are registered trademarks of Nintendo<br/> Last updated March 1998 </b> </td> </tr>
</tbody></table>
</p>
</div>
