# osVoiceCountSyllables

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceCountSyllables.html)

<div> <table> <tbody><tr> <td> <br/><br/> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td> </td> </tr>
</tbody></table>
<br/> <h2> osVoiceCountSyllables </h2>
<b>Syntax</b><br/> <pre>#include &lt;ultra64.h&gt;&#10;&#10;void osVoiceCountSyllables(u8 *word, u32 *syllable);&#10;</pre>
<p> <b>Explanation</b> <br/> The osVoiceCountSyllables() function is for calculating how many syllables there are when registering a specific word in the Voice Recognition System.  By using this function, you can later determine how many words can be registered in the dictionary.  It is convenient to use the function during debugging or when asking the game player to input registered words. </p>
<p> "word" specifies the word (SJIS) to registered.  The number of semisyllables resulting from the calculation is substituted for *syllables. </p>
<p> The total number of semisyllables which can be registered in the Voice Recognition System dictionary is 880 (440 syllables).  If more than this are registered with the osVoiceSetWord() function, a CONT_ERR_VOICE_MEMORY error will occur. </p>
<p> The number of semisyllables is calculated as follows.  One semisyllable per word must be added as an offset value. </p>
<p> <table> <tbody><tr> <td><b>Type of Syllable</b></td> <td><b>Number of Semisyllables</b></td> <td><b>Conditions</b></td> </tr>
<tr> <td>Vowel only</td> <td>2</td> <td>Start of word</td> </tr>
<tr> <td>Vowel only</td> <td>1</td> <td>Anywhere but start of word</td> </tr>
<tr> <td>Consonant + vowel</td> <td>2</td> <td>Start of word, or anywhere but when start of word is Romanized by k, t, c, or p</td> </tr>
<tr> <td>Consonant + vowel</td> <td>3</td> <td>Anywhere but start of word, anywhere except when preceding character is a small "tsu," or when start of word is Romanized by k, t, c, or p</td> </tr>
<tr> <td>Consonant + diphthong</td> <td>2</td> <td>Small "ya" and the like.  Start of word or when start of word is Romanized by k, t, c, or p</td> </tr>
<tr> <td>Consonant + diphthong</td> <td>3</td> <td>Small "ya" and the like. Anywhere but start of word, anywhere except when preceding character is a small "tsu," or when start of word is Romanized by k, t, c, or p</td> </tr>
<tr> <td>"n"</td> <td>1</td> <td>none</td> </tr>
<tr> <td>Long "�"</td> <td>	1</td> <td>none</td> </tr>
<tr> <td>Assimilated sound - small "tsu"</td> <td>	1</td> <td>none</td> </tr>
</tbody></table>
</p>
<p> <b>See Also</b> <br/> <a href="osVoiceCheckWord.md">osVoiceCheckWord</a><br/> <a href="osVoiceClearDictionary.md">osVoiceClearDictionary</a><br/> <a href="osVoiceControlGain.md">osVoiceControlGain</a><br/> <a href="osVoiceGetReadData.md">osVoiceGetReadData</a><br/> <a href="osVoiceInit.md">osVoiceInit</a><br/> <a href="osVoiceMaskDictionary.md">osVoiceMaskDictionary</a><br/><a href="osVoiceSetWord.md">osVoiceSetWord</a><br/> <a href="osVoiceStartReadData.md">osVoiceStartReadData</a><br/> <a href="osVoiceStopReadData.md">osVoiceStopReadData</a><br/> </p>
<p> <br/> <table> <tbody><tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
<tr> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> <td colspan="1"> </td> </tr>
</tbody></table>
<table> <tbody><tr> <td><br/><br/> </td> </tr>
<tr> <td> <b>Nintendo<sup>®</sup> Confidential</b><br/><br/><b>Warning:</b> all information in this document is confidential and covered by a non-disclosure agreement. You are responsible for keeping this information confidential and protected. Nintendo will vigorously enforce this responsibility.<br/><br/> <b><br/> Copyright © 1998<br/> Nintendo of America Inc. All rights reserved<br/>Nintendo and N64 are registered trademarks of Nintendo<br/> Last updated March 1998 </b> </td> </tr>
</tbody></table>
</p>
</div>
