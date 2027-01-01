# osVoiceSetWord

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceSetWord.html)

<div> <table> <tbody><tr> <td> <br/><br/> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td> </td> </tr>
</tbody></table>
<br/> <h2> osVoiceSetWord </h2>
<b>Syntax</b><br/> <pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceSetWord(OSVoiceHandle *hd, u8 *word) &#10;</pre>
<p> <b>Explanation</b> <br/> The osVoiceSetWord() function is for registering words in the Voice Recognition System dictionary. </p>
<p> <b>hd</b> is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="osVoiceInit.md">osVoiceInit()</a> function before the osVoiceSetWord() function is called. The word (SJIS) to be registered is specified in "word."  The word can be up to 17 characters long. Since calling the osVoiceSetWord() function once registers one word, execute osVoiceSetWord() multiple times to register multiple words.  The number of words registered must match the number set by the <a href="osVoiceClearDictionary.md">osVoiceClearDictionary()</a> function.  Please note that an error will be generated when the <a href="osVoiceStartReadData.md">osVoiceStartReadData()</a> function is executed, if the number of words registered is greater than or less than the specified number of words. </p>
<p> The maximum number of words which can be registered in the dictionary is about 80 words, assuming 5 syllables per word.  Therefore, while the maximum number of words which can be registered is set at 255, if there are several syllables per word, the dictionary may subsequently overflow the memory.  In this case, voice recognition can be executed without an error being caused by the osVoiceStartReadData() function even if the number of registered words is less than the number set by the <a href="osVoiceClearDictionary.md">osVoiceClearDictionary()</a> function. </p>
<p> The characters which can be registered and their codes are shown in the table below. </p>
<p> <table> <tbody><tr><td><img alt="t26-08-01.gif" src="figures/t26-08-01.gif"/></td></tr>
</tbody></table>
</p>
<p> In addition, the following restrictions apply to character combinations when registering words.  Use the <a href="osVoiceCheckWord.md">osVoiceCheckWord()</a> function to check whether or not the word that you are trying to register can be registered in the Voice Recognition System.  Use this in the case of game applications in which registered words will be input during debugging or by the game player. </p>
<p> </p>
<p> <table> <tbody><tr><td><b>Usage</b></td> <td><b>Character</b></td></tr>
<tr> <td>No limitation on use</td> <td><img alt="t26-08-03.1.gif" src="figures/t26-08-03.1.gif"/></td> </tr>
<tr> <td>Can be used only after specified characters <br/>(Combinable characters)</td> <td><img alt="t26-08-03.2.gif" src="figures/t26-08-03.2.gif"/></td> </tr>
<tr> <td>Cannot be used at the beginning of a word</td> <td><img alt="t26-08-03.3.gif" src="figures/t26-08-03.3.gif"/></td> </tr>
<tr> <td>Cannot be used at the end of a word</td> <td><img alt="t26-08-03.4.gif" src="figures/t26-08-03.4.gif"/></td> </tr>
<tr> <td>Cannot be used in front of "�"</td> <td><img alt="t26-08-03.5.gif" src="figures/t26-08-03.5.gif"/></td> </tr>
<tr> <td>Cannot be used after "tsu" or "tsu"</td> <td><img alt="t26-08-03.6.gif" src="figures/t26-08-03.6.gif"/></td> </tr>
<tr><td>Combinations which cannot be used</td> <td><img alt="t26-08-03.7.gif" src="figures/t26-08-03.7.gif"/></td></tr>
</tbody></table>
</p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> <b>CONT_ERR_VOICE_WORD</b> <br/> A word containing improper characters has been registered.  The set word is invalidated and the word number is not incremented.  Execute the osVoiceSetWord() function to register a proper word. </p>
<p> <b>CONT_ERR_VOICE_MEMORY</b> <br/> Dictionary memory overflow.  However, if the recognition command is executed in this condition, normal recognition processing can be performed even if the number of words which have been set is less than the number of words set by the <a href="osVoiceClearDictionary.md">osVoiceClearDictionary()</a> function.  When this error is generated, manage the number of words actually set on the application side. </p>
<p> <b>See Also</b> <br/> <a href="osVoiceClearDictionary.md">osVoiceClearDictionary</a><br/> <a href="osVoiceControlGain.md">osVoiceControlGain</a><br/> <a href="osVoiceCountSyllables.md">osVoiceCountSyllables</a><br/> <a href="osVoiceGetReadData.md">osVoiceGetReadData</a><br/> <a href="osVoiceInit.md">osVoiceInit</a><br/> <a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a><br/><a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a><br/> <a href="osVoiceStartReadData.md">osVoiceStartReadData</a><br/> <a href="osVoiceStopReadData.md">osVoiceStopReadData</a><br/> </p>
<p> <br/> <table> <tbody><tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td><br/><br/> </td> </tr>
<tr> <td> <b>Nintendo<sup>®</sup> Confidential</b><br/><br/><b>Warning:</b> all information in this document is confidential and covered by a non-disclosure agreement. You are responsible for keeping this information confidential and protected. Nintendo will vigorously enforce this responsibility.<br/><br/> <b><br/> Copyright © 1998<br/> Nintendo of America Inc. All rights reserved<br/>Nintendo and N64 are registered trademarks of Nintendo<br/> Last updated March 1998 </b> </td> </tr>
</tbody></table>
</p>
</div>
