# osVoiceInit

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceInit.html)

<div> <table> <tbody><tr> <td> <br/><br/> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td> </td> </tr>
</tbody></table>
<br/> <h2> osVoiceInit </h2>
<b>Syntax</b><br/> <pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceInit(OSMesgQueue *siMessageQ, OSVoiceHandle *hd, int channel); &#10;</pre>
<p> <b>Explanation</b> <br/> The osVoiceInit() function initializes the Voice Recognition System.  It initializes both the hardware and the Voice Recognition System control structure.  Consequently, there is no need to initialize the hd structure on the application side.  Call this function first when using the Voice Recognition System. </p>
<p> It is recommended that you check to see which device is connected to a particular port prior to initialization. Standard controllers and  peripheral devices other than the Voice Recognition System may be inserted into the controller ports as well.  This check can be accomplished with the osContStartQuery() function and the osContGetQuery() function.  The Voice Recognition System is connected if the value of the member variable "errno" of the OSContStatus structure is 0 (zero), and if the AND (logical product) of the value for type and CONT_TYPE_MASK is CONT_TYPE_VOICE. </p>
<p> <b>siMessageQ</b> is the message queue initialized in connection with OS_EVENT_SI.  Please refer to the osSetEventMesg() function in the <i>"N64 Function Reference Manual,"</i> regarding how to establish this connection. </p>
<p> <b>channel</b> is the channel number of the controller port to which the Voice Recognition Unit is connected.  It is a value 0~3. </p>
<p> The Voice Recognition System control structure OSVoiceHandle is configured as follows. </p>
<pre>typedef struct {&#10;   OSMesgQueue	*__mq;		/* SI message queue */&#10;   int			__channel;	/* Controller port No. */&#10;   s32			__mode;	/* Used within the OS */&#10;   u8			cmd_status;	/* Command status */&#10;} OSVoiceHandle;&#10;</pre>
<p> Do not change the values of these various members in the application.  In addition, the only member variable which is referred to and which has any meaning is cmd_status. The member variables other than cmd_status are used by the system and therefore do not need to be referred to by the application. </p>
<p> The member variable "cmd_status" indicates the voice recognition command status. When the voice recognition command status is checked within the <a href="osVoiceGetReadData.md">osVoiceGetReadData()</a> function�s voice recognition library, that value is kept in cmd_status.  The following values can be handled by cmd_status.  Please see the N64 Online Programming Manual, <a href="vrs.md#04.2">Section 26.8.4.2, "Status When Voice Recognition is Running,"</a> for details on each status. </p>
<p> <table> <tbody><tr><td><b>Definition Name</b></td> <td><b>Value</b></td> <td><b>Description</b></td></tr>
<tr> <td>VOICE_STATUS_READY</td> <td>0</td> <td>Stop/End</td></tr>
<tr> <td>VOICE_STATUS_START</td> <td>1</td> <td>Voice Undetected (no voice input)</td></tr>
<tr> <td>VOICE_STATUS_CANCEL</td> <td>3</td> <td>Cancel (cancel extraneous noise)</td></tr>
<tr> <td>VOICE_STATUS_BUSY</td> <td>5</td> <td>Detected/Detecting (voice being input, recognition processing under way)</td></tr>
<tr> <td>VOICE_STATUS_END</td> <td>7</td> <td>End recognition processing (enable execution of Get Recognition Results command)</td></tr>
</tbody></table>
</p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <b>See Also</b> <br/> <a href="https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osContInit.html">osContInit</a><br/> <a href="osVoiceCheckWord.md">osVoiceCheckWord</a><br/> <a href="osVoiceClearDictionary.md">osVoiceClearDictionary</a><br/> <a href="osVoiceControlGain.md">osVoiceControlGain</a><br/> <a href="osVoiceCountSyllables.md">osVoiceCountSyllables</a><br/> <a href="osVoiceGetReadData.md">osVoiceGetReadData</a><br/> <a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a><br/><a href="osVoiceSetWord.md">osVoiceSetWord</a><br/> <a href="osVoiceStartReadData.md">osVoiceStartReadData</a><br/> <a href="osVoiceStopReadData.md">osVoiceStopReadData</a><br/> </p>
<p> <br/> <table> <tbody><tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td><br/><br/> </td> </tr>
<tr> <td> <b>Nintendo<sup>®</sup> Confidential</b><br/><br/><b>Warning:</b> all information in this document is confidential and covered by a non-disclosure agreement. You are responsible for keeping this information confidential and protected. Nintendo will vigorously enforce this responsibility.<br/><br/> <b><br/> Copyright © 1998<br/> Nintendo of America Inc. All rights reserved<br/>Nintendo and N64 are registered trademarks of Nintendo<br/> Last updated March 1998 </b> </td> </tr>
</tbody></table>
</p>
</div>
