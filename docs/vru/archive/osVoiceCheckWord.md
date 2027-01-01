# osVoiceCheckWord

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceCheckWord.html)

<div> <table> <tbody><tr> <td> <br/><br/> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td> </td> </tr>
</tbody></table>
<br/> <h2> osVoiceCheckWord </h2>
<b>Syntax</b><br/> <pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceCheckWord(u8 *word);&#10;</pre>
<p> <b>Explanation</b> <br/> The osVoiceCheckWord() function is for checking whether or not a specified word can be registered in the Voice Recognition System.  Use this when the words to be registered will be input during debugging or by the game player. </p>
<p> "word" specifies the word (SJIS) to be registered. </p>
<p> An error will be returned if a word is specified which contains a character combination which does not satisfy the conditions listed in the table below. </p>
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
<p> <b>CONT_ERR_VOICE_WORD</b> <br/> The word cannot be registered.  This word cannot be registered in the voice recognition dictionary. </p>
<p> <b>See Also</b> <br/> <a href="osVoiceClearDictionary.md">osVoiceClearDictionary</a><br/> <a href="osVoiceControlGain.md">osVoiceControlGain</a><br/> <a href="osVoiceCountSyllables.md">osVoiceCountSyllables</a><br/> <a href="osVoiceGetReadData.md">osVoiceGetReadData</a><br/> <a href="osVoiceInit.md">osVoiceInit</a><br/> <a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a><br/><a href="osVoiceSetWord.md">osVoiceSetWord</a><br/> <a href="osVoiceStartReadData.md">osVoiceStartReadData</a><br/> <a href="osVoiceStopReadData.md">osVoiceStopReadData</a><br/> </p>
<p> <br/> <table> <tbody><tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td><br/><br/> </td> </tr>
<tr> <td> <b>Nintendo<sup>®</sup> Confidential</b><br/><br/><b>Warning:</b> all information in this document is confidential and covered by a non-disclosure agreement. You are responsible for keeping this information confidential and protected. Nintendo will vigorously enforce this responsibility.<br/><br/> <b><br/> Copyright © 1998<br/> Nintendo of America Inc. All rights reserved<br/>Nintendo and N64 are registered trademarks of Nintendo<br/> Last updated March 1998 </b> </td> </tr>
</tbody></table>
</p>
</div>
