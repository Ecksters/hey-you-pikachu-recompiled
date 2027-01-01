# Nintendo 64 programming manual §26.8 · v5.2

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man-v5-2/allman52/pro-man/pro26/26-08.htm)

<div><h1>26.8 Voice Recognition System</h1>
<p> </p>
<hr/> <p> <a name="01"></a> </p>
<h2>26.8.1 Voice Recognition System Definition</h2>
<p> The Voice Recognition System is a peripheral device for the N64 which makes it possible for words spoken by the user to be recognized during an N64 game. To use the system, insert the plug on the Voice Recognition Unit into the N64 controller port, thereby connecting the special microphone on the Voice Recognition Unit. This makes it possible to make the characters in the game move and respond by voice in addition to the conventional controller-only interface. This allows the game to proceed with a sense of "realism", for instance, allowing the player to give verbal commands which put secondary characters into action, while moving the main character with the controller. </p>
<p> </p>
<hr/> <p> <a name="02"></a> </p>
<h2>26.8.2 Features of the Voice Recognition System</h2>
<p> The main features of the Voice Recognition System are shown below. </p>
<table> <tbody><tr> <td> <p><b>Item</b></p>
</td> <td> <p><b>Function</b></p>
</td></tr>
<tr> <td> <p> Voice recognition format </p>
</td> <td> <p> Semisyllabic voice recognition system *1 </p>
</td></tr>
<tr> <td> <p> Language recognized </p>
</td> <td> <p> Japanese words (delineates one word by a 0.4 second silence after pronunciation is completed) </p>
</td></tr>
<tr> <td> <p> Speakers recognized </p>
</td> <td> <p> Any speaker (speaker needs no specific prior training) </p>
</td></tr>
<tr> <td> <p> Maximum registered words </p>
</td> <td> <p> Maximum 255 words (about 80 words at 5 syllables per word) *2 </p>
</td></tr>
<tr> <td> <p> Characters per word </p>
</td> <td> <p> Maximum 17 characters </p>
</td></tr>
<tr> <td> <p> Text registration method </p>
</td> <td> <p> Enter using shift-JIS code </p>
</td></tr>
<tr> <td> <p> Maximum pronunciation length </p>
</td> <td> <p> About 10 seconds (any sound in excess of the maximum pronunciation length is processed as noise) </p>
</td></tr>
<tr> <td> <p> Recognition result output method </p>
</td> <td> <p> Words closest to voice input are output ranked 1<sup>st</sup> ~ 5<sup>th</sup> </p>
</td></tr>
</tbody></table>
<p> *1 Words are comprised of syllables. Syllables divided into two parts by the center of the vowels are called "semisyllables".<br/> *2 Use <code>osVoiceCountSyllables</code>() function, described later, to obtain the number of semisyllables in a word. </p>
<p> </p>
<hr/> <p> <a name="03"></a> </p>
<h2>26.8.3 Voice Recognition System Configuration</h2>
<p> The Voice Recognition System configuration is shown below. The system is used by inserting the plug on the Voice Recognition Unit into the N64 controller port, thereby connecting the special microphone on the Voice Recognition Unit. Since power is supplied by the N64, batteries are not needed. </p>
<p> <img alt="f26-08-01.gif" src="figures/f26-08-01.gif"/> </p>
<p> </p>
<hr/> <p> <a name="04"></a> </p>
<h2>26.8.4 Voice Recognition Structure</h2>
<p> </p>
<p> </p>
<hr/> <p> <a name="04-01"></a> </p>
<h3>26.8.4.1 Voice Recognition Structure</h3>
<p> Words to be recognized by the Voice Recognition System are placed in a registered word dictionary. Words can be freely registered in the registered word dictionary from the program side. The words which are determined to match closest to the voice input, are output from among these registered words. The Voice Recognition structure is shown in the figure below.  A description of each step follows. </p>
<p> <img alt="v52-f26-08-02.gif" src="figures/v52-f26-08-02.gif"/> </p>
<p> <b>(1) Registration of word data to dictionary</b> </p>
<p> Input the words that are to be recognized using the SJIS code. The words which have been input are converted to the format necessary for voice recognition processing and registered in the dictionary. </p>
<p> <b>(2) Voice input</b> </p>
<p> The user's voice is input via the special microphone connected to the Voice Recognition System. The input voice is then converted into the format necessary for voice recognition processing. </p>
<p> <b>(3) Comparison between input voice pattern and registered words</b> </p>
<p> The voice input is compared with the patterns of the words registered in the dictionary and a distance value (a numeric value expressing how different the voice input is from the word to which it is being compared) is computed. </p>
<p> <b>(4) Output of similar word ranking</b> </p>
<p> The words from among those words registered in the dictionary with the smallest distance values are output ranked in order from  1<sup>st</sup> ~ 5<sup>th</sup> place. </p>
<p> </p>
<p> </p>
<hr/> <p> <a name="04-02"></a> </p>
<h3>26.8.4.2 Status When Voice Recognition is Running</h3>
<p> Changes in status while voice recognition is running are explained below. There are 5 command statuses during voice recognition execution. </p>
<ul> <li>Stop/End (VOICE_STATUS_READY) </li></ul>
<ul> <li>Voice Undetected (VOICE_STATUS_START) </li></ul>
<ul> <li>Cancel (VOICE_STATUS_CANCEL) </li></ul>
<ul> <li>Detected/Detecting (VOICE_STATUS_BUSY) </li></ul>
<ul> <li>End Recognition Processing (VOICE_STATUS_END) </li></ul>
<p> The processing flow is shown in the figure below.  A description of each step follows. </p>
<p> <img alt="f26-08-03.gif" src="figures/f26-08-03.gif"/> </p>
<ul> <li>Status is VOICE_STATUS_READY when voice recognition processing is not being performed. </li></ul>
<ul> <li>If a voice is not detected after the Start Voice Recognition command has been executed, the status switches to VOICE_STATUS_START. </li></ul>
<ul> <li>If a noise is input for a short time which cannot be recognized as a word, the status switches to VOICE_STATUS_CANCEL. VOICE_STATUS_CANCEL is the same condition as VOICE_STATUS_START, in which some noise or voice input can be accepted. </li></ul>
<ul> <li>When a voice is detected and recognition processing is executed, the status switches to VOICE_STATUS_BUSY. </li></ul>
<ul> <li>A lapse of 0.4 seconds after voice input is seen as the end of voice input. Recognition processing is terminated, and the status switches to VOICE_STATUS_END. </li></ul>
<ul> <li>After switching to VOICE_STATUS_END, the status returns to VOICE_STATUS_READY after several seconds have lapsed. </li></ul>
<p> When the status moves from VOICE_STATUS_END to VOICE_STATUS_READY or is VOICE_STATUS_END, the Get Recognition Results command can be executed. If the Get Recognition Results command is executed while the status is VOICE_STATUS_END, the status will switch to VOICE_STATUS_READY after completion of the Get Recognition Results command. Once the status has switched to VOICE_STATUS_READY, the next Start Recognition command can be executed. </p>
<p> The variable which indicates the current status is stored in the voice recognition system control structure. Please see <a href="#06-01">Section 26.8.6.1 "Initialize Voice Recognition System"</a> for details. </p>
<p> </p>
<hr/> <p> <a name="05"></a> </p>
<h2>26.8.5 Assembling the Voice Recognition System Program</h2>
<p> Following is a simple example of the flow of a program for performing voice recognition. </p>
<table> <tbody><tr> <td><img alt="f26-08-04.gif" src="figures/f26-08-04.gif"/></td> <td>First, initialize the Voice Recognition System. Next, initialize<br/> the registered word dictionary and register the words to be recognized. Once word registration is completed, the program moves to voice recognition processing. By starting voice recognition, voice input from the microphone can be acquired as words. Execute the Get Voice Recognition Results function to acquire a word. <br/> The library functions for the Voice Recognition System which perform processing at each step of the flow are explained in Section 8.6. Detailed programming procedures, including error branching, etc., are explained in Section 8.7.<br/> </td></tr>
</tbody></table>
<p> </p>
<hr/> <p> <a name="06"></a> </p>
<h2>26.8.6 Voice Recognition System Function Specifications</h2>
<p> The library functions used when the Voice Recognition System is handled by an N64 program are explained below. There are a total of 10 Voice Recognition System-related functions. </p>
<ul> <li>Initialize Voice Recognition System (<code>osVoiceInit</code>()) </li></ul>
<ul> <li>Initialize Registered Word Dictionary (<code>osVoiceClearDictionary</code>()) </li></ul>
<ul> <li>Register Words into Dictionary (<code>osVoiceSetWord</code>()) </li></ul>
<ul> <li>Check Registerable Words (<code>osVoiceCheckWord</code>()) </li></ul>
<ul> <li>Count Semisyllables in Word (<code>osVoiceCountSyllables</code>()) </li></ul>
<ul> <li>Mask Registered Words (<code>osVoiceMaskDictionary</code>()) </li></ul>
<ul> <li>Start Voice Recognition (<code>osVoiceStartReadData</code>()) </li></ul>
<ul> <li>Acquire Registration Results (<code>osVoiceGetReadData</code>()) </li></ul>
<ul> <li>Forcibly Stop Recognition Processing (<code>osVoiceStopReadData</code>()) </li></ul>
<ul> <li>Adjust Input Gain (<code>osVoiceControlGain</code>()) </li></ul>
<p> </p>
<p> </p>
<hr/> <p> <a name="06-01"></a> </p>
<h3>26.8.6.1 Initialize Voice Recognition System</h3>
<p> <b>Function</b> </p>
<p> <code>osVoiceInit</code> </p>
<p><i>Initialize Voice Recognition System control structure and hardware</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;s32 osVoiceInit(OSMesgQueue *siMessageQ, OSVoiceHandle *hd, int channel);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>siMessageQ</b> </dt><dd>Initialized message queue associated with OS_EVENT_SIOS_EVENT_SI </dd><dt><b>hd</b> </dt><dd>Voice Recognition System control structure </dd><dt><b>channel</b> </dt><dd>Controller channel number </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceInit</code>() function initializes the Voice Recognition System. It initializes both the hardware and the Voice Recognition System control structure. Consequently, there is no need to initialize the hd structure on the application side. Call this function first when using the Voice Recognition System. </p>
<p> It is recommended that you check to see which device is connected to a particular port prior to initialization. Standard controllers and peripheral devices other than the Voice Recognition System may be inserted into the controller ports as well. This check can be accomplished with the <code>osContStartQuery</code>() function and the <code>osContGetQuery</code>() function. The Voice Recognition System is connected if the value of the member variable "errno" of the OSContStatus structure is 0 (zero), and if the AND (logical product) of the value for type and CONT_TYPE_MASK is CONT_TYPE_VOICE. </p>
<p> siMessageQ is the message queue initialized in connection with OS_EVENT_SI. Please refer to the <a href="https://ultra64.ca/files/documentation/online-manuals/man-v5-2/allman52/n64man/os/osSetEventMesg.htm">osSetEventMesg()</a> function regarding how to establish this connection. channel is the channel number of the controller port to which the Voice Recognition Unit is connected. It is a value 0~3. </p>
<p> The Voice Recognition System control structure OSVoiceHandle is configured as follows: </p>
<pre>typedef struct {&#10;        OSMesgQueue *__mq;      /* SI message queue */&#10;        int  __channel;     /* Controller port No. */&#10;        s32 __mode;             /* Used within the OS */&#10;        u8 cmd_status;          /* Command status */&#10;} OSVoiceHandle;&#10;</pre>
<p> Do not change the values of these various members in the application. In addition, the only member variable which is referred to and which has any meaning is cmd_status. The member variables other than cmd_status are used by the system and therefore do not need to be referred to by the application. </p>
<p> The member variable cmd_status indicates the voice recognition command status. When the voice recognition command status is checked within the voice recognition library, that value is stored in cmd_status. Specifically,the following function calls update the values. </p>
<blockquote> <p> <code>osVoiceInit</code>()<br/> <code>osVoiceClearDictionary</code>()<br/> <code>osVoiceSetWord</code>()<br/> <code>osVoiceMaskDictionary</code>()<br/> <code>osVoiceStartReadData</code>()<br/> <code>osVoiceStopReadData()</code><br/> <code>osVoiceGetReadData</code>() </p>
</blockquote> <p> The following values can be handled by cmd_status. Please see <a href="#04-02">Section 26.8.4.2 "Status When Voice Recognition is Running"</a> for details on each status. </p>
<table> <tbody><tr> <td> <p> <b>Definition Name</b> </p>
</td> <td> <p> <b>Value</b> </p>
</td> <td> <p> <b>Description</b> </p>
</td></tr>
<tr> <td> <p> VOICE_STATUS_READY </p>
</td> <td> <p> 0 </p>
</td> <td> <p> Stop/End </p>
</td></tr>
<tr> <td> <p> VOICE_STATUS_START </p>
</td> <td> <p> 1 </p>
</td> <td> <p> Voice Undetected (no voice input) </p>
</td></tr>
<tr> <td> <p> VOICE_STATUS_CANCEL </p>
</td> <td> <p> 3 </p>
</td> <td> <p> Cancel (cancel extraneous noise) </p>
</td></tr>
<tr> <td> <p> VOICE_STATUS_BUSY </p>
</td> <td> <p> 5 </p>
</td> <td> <p> Detected/Detecting (voice being input, recognition processing under way) </p>
</td></tr>
<tr> <td> <p> VOICE_STATUS_END </p>
</td> <td> <p> 7 </p>
</td> <td> <p> End recognition processing (enable execution of Get Recognition Results command) </p>
</td></tr>
</tbody></table>
<p> The returned value is an error code. A 0 (zero) is returned when processing ends normally. If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> </p>
<p> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> </p>
<p> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> </p>
<p> There was no response from the Voice Recognition System. There may be a problem with the hardware. </p>
<p> <b>CONT_ERR_CONTRFAIL</b> </p>
<p> There was a data transmission failure. There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> </p>
<p> There is an error in the function call method or in the argument. This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> </p>
<hr/> <h3><a name="06-02"></a>26.8.6.2 Initialize Registered Word Dictionary</h3>
<p> <b>Function</b> </p>
<p> <code>osVoiceClearDictionary</code> </p>
<p><i>Initialize Registered Word Dictionary</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;s32 osVoiceClearDictionary(OSVoiceHandle *hd, u8 words);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>hd</b> </dt><dd>Voice Recognition System control structure </dd><dt><b>words</b> </dt><dd>Number of words registered </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceClearDictionary</code>() function initializes the registered word dictionary for the Voice Recognition System. The dictionary is initialized so that the specified number of words can be registered in the dictionary. Words cannot be registered with the <code>osVoiceSetWord</code> before the dictionary is initialized with the <code>osVoiceClearDictionary</code>() function. </p>
<p> hd is the Voice Recognition System control structure. The Voice Recognition System must be initialized with the <code>osVoiceInit</code>() function before the <code>osVoiceClearDictionary</code>() function is called. The number of words to be registered is specified in words. 1~255 words can be registered in the dictionary. </p>
<p> The returned value is an error code. A 0 (zero) is returned when processing ends normally. If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> </p>
<p> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> </p>
<p> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> </p>
<p> There was no response from the Voice Recognition System. There may be a problem with the hardware. </p>
<p> <b>CONT_ERR_CONTRFAIL</b> </p>
<p> There was a data transmission failure. There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> </p>
<p> There is an error in the function call method or in the argument. This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> </p>
<hr/> <h3><a name="06-03"></a>26.8.6.3 Register Words into Dictionary</h3>
<p> <b>Function</b> </p>
<p> <code>osVoiceSetWord</code> </p>
<p><i>Register Words into Voice Recognition System Dictionary</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;s32 osVoiceSetWord(OSVoiceHandle *hd, u8 *word);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>hd</b> </dt><dd>Voice Recognition System control structure </dd><dt><b>word</b> </dt><dd>Word to be registered </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceSetWord</code>() function is for registering words in the Voice Recognition System dictionary. hd is the Voice Recognition System control structure. The Voice Recognition System must be initialized with the <code>osVoiceInit</code>() function before the <code>osVoiceSetWord</code>() function is called. </p>
<p> The word (SJIS) to be registered is specified in word. The word can be up to 17 characters long. Since calling the <code>osVoiceSetWord</code>() function once registers one word, execute <code>osVoiceSetWord</code>() multiple times to register multiple words. The number of words registered must match the number set by the <code>osVoiceClearDictionary</code>() function. Please note that an error will be generated when the <code>osVoiceStartReadData</code>() function is executed, if the number of words registered is greater than or less than the specified number of words. </p>
<p> The maximum number of words which can be registered in the dictionary is about 80 words, assuming 5 syllables per word. Therefore, while the maximum number of words which can be registered is set at 255, if there are several syllables per word, the dictionary may subsequently overflow the memory. In this case, voice recognition can be executed without an error being caused by the  <code>osVoiceStartReadData</code>() function even if the number of registered words is less than the number set by the <code>osVoiceClearDictionary</code>() function. </p>
<p> The characters which can be registered and their codes are shown in the table below. </p>
<p> <br/> <table> <tbody><tr><td> <img alt="v52-t26-08-01.gif" src="figures/v52-t26-08-01.gif"/></td></tr>
</tbody></table>
</p>
<p> In addition, the following restrictions apply to character combinations when registering words. Use the <code>osVoiceCheckWord</code>() function to check whether or not the word that you are trying to register can be registered in the Voice Recognition System. Use this in the case of game applications in which registered words will be input during debugging or by the game player. </p>
<br/> <table> <tbody><tr><td><b>Usage</b> </td><td><b>Character</b></td></tr>
<tr> <td>No limitation on use</td> <td><img alt="t26-08-02.1.gif" src="figures/t26-08-02.1.gif"/></td> </tr>
<tr> <td>Can be used only after specified characters <br/>(Combinable characters)</td> <td><img alt="t26-08-02.2.gif" src="figures/t26-08-02.2.gif"/></td> </tr>
<tr> <td>Cannot be used at the beginning of a word</td> <td><img alt="t26-08-02.3.gif" src="figures/t26-08-02.3.gif"/></td> </tr>
<tr> <td>Cannot be used at the end of a word</td> <td><img alt="t26-08-02.4.gif" src="figures/t26-08-02.4.gif"/></td> </tr>
<tr> <td>Cannot be used in front of "-"</td> <td><img alt="t26-08-02.5.gif" src="figures/t26-08-02.5.gif"/></td> </tr>
<tr> <td>Cannot be used after small "tsu"</td> <td><img alt="t26-08-02.6.gif" src="figures/t26-08-02.6.gif"/></td> </tr>
<tr><td>Combinations which cannot be used</td> <td><img alt="t26-08-02.7.gif" src="figures/t26-08-02.7.gif"/></td></tr>
</tbody></table>
<p> The returned value is an error code. A 0 (zero) is returned when processing ends normally. If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> </p>
<p> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE </b> </p>
<p> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE </b> </p>
<p> There was no response from the Voice Recognition System. There may be a problem with the hardware. </p>
<p> <b>CONT_ERR_CONTRFAIL</b> </p>
<p> There was a data transmission failure. There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> </p>
<p> There is an error in the function call method or in the argument. This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> This error will also occur when you attempt to register more words than specified with the <code>osVoiceClearDictionary</code>() function. </p>
<p> <b>CONT_ERR_VOICE_WORD</b> </p>
<p> A word containing improper characters has been registered. The set word is invalidated and the word number is not incremented. Execute the <code>osVoiceSetWord</code>() function to register a proper word. </p>
<p> <b>CONT_ERR_VOICE_MEMORY</b> </p>
<p> This indicates a dictionary memory overflow. However, if the recognition command is executed in this condition, normal recognition processing can be performed even if the number of words which have been set is less than the number of words set by the <code>osVoiceClearDictionary</code>() function. When this error is generated, control the number of words actually set on the application side. </p>
<p> </p>
<hr/> <h3><a name="06-04"></a>26.8.6.4 Check Registerable Words</h3>
<p> <b>Function</b> </p>
<p> <code>osVoiceCheckWord</code> </p>
<p><i>Check to see if the target word can be registered in the dictionary</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;s32 osVoiceCheckWord(u8 *word);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>word</b> </dt><dd>Word to be registered </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceCheckWord</code>() function is for checking whether or not a specified word can be registered in the Voice Recognition System. Use this when the words to be registered will be input during debugging or by the game player. </p>
<p> <b>word</b> specifies the word (SJIS) to be registered. An error will be returned if a word is specified which contains a character combination which does not satisfy the conditions listed in the table below. </p>
<br/> <table> <tbody><tr><td><b>Usage</b></td> <td><b>Character</b></td></tr>
<tr> <td>No limitation on use</td> <td><img alt="t26-08-03.1.gif" src="figures/t26-08-03.1.gif"/></td> </tr>
<tr> <td>Can be used only after specified characters <br/>(Combinable characters)</td> <td><img alt="t26-08-03.2.gif" src="figures/t26-08-03.2.gif"/></td> </tr>
<tr> <td>Cannot be used at the beginning of a word</td> <td><img alt="t26-08-03.3.gif" src="figures/t26-08-03.3.gif"/></td> </tr>
<tr> <td>Cannot be used at the end of a word</td> <td><img alt="t26-08-03.4.gif" src="figures/t26-08-03.4.gif"/></td> </tr>
<tr> <td>Cannot be used in front of "-"</td> <td><img alt="t26-08-03.5.gif" src="figures/t26-08-03.5.gif"/></td> </tr>
<tr> <td>Cannot be used after small "tsu"</td> <td><img alt="t26-08-03.6.gif" src="figures/t26-08-03.6.gif"/></td> </tr>
<tr><td>Combinations which cannot be used</td> <td><img alt="t26-08-03.7.gif" src="figures/t26-08-03.7.gif"/></td></tr>
</tbody></table>
<p> </p>
<p> The returned value is an error code. A 0 (zero) is returned when processing ends normally. If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_VOICE_WORD</b> </p>
<p> The word cannot be registered. This word cannot be registered in the voice recognition dictionary. </p>
<p> </p>
<hr/> <h3><a name="06-05"></a>26.8.6.5 Count Semisyllables in Word</h3>
<p> <b>Function</b> </p>
<p> <code>osVoiceCountSyllables</code> </p>
<p><i>Count the number of semisyllables in word</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;void osVoiceCountSyllables(u8 *word, u32 *syllable);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>word</b> </dt><dd>Word to be registered </dd><dt><b>syllable</b> </dt><dd>Number of semisyllables in word (Number of syllables times two) </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceCountSyllables</code>() function is for calculating how many syllables there are when registering a specific word in the Voice Recognition System. By using this function, you can later determine how many words can be registered in the dictionary. It is convenient to use the function during debugging or when asking the game player to input registered words. </p>
<p> <b>word</b> specifies the word (SJIS) to registered. The number of semisyllables resulting from the calculation is substituted for *syllables. </p>
<p> The total number of semisyllables which can be registered in the Voice Recognition System dictionary is 880 (440 syllables). If more than this are registered with the <code>osVoiceSetWord</code>() function, a CONT_ERR_VOICE_MEMORY error will occur. </p>
<p> The number of semisyllables is calculated as follows. One semisyllable per word must be added as an offset value. </p>
<table> <tbody><tr> <td> <p> <b>Type of Syllable</b> </p>
</td> <td> <p> <b>Number of Semisyllables</b> </p>
</td> <td> <p> <b>Conditions</b> </p>
</td></tr>
<tr> <td> <p> Vowel only </p>
</td> <td> <p> 2 </p>
</td> <td> <p> Start of word </p>
</td></tr>
<tr> <td> <p> Vowel only </p>
</td> <td> <p> 1 </p>
</td> <td> <p> Anywhere but start of word </p>
</td></tr>
<tr> <td> <p> Consonant + vowel </p>
</td> <td> <p> 2 </p>
</td> <td> <p> Start of word, or anywhere but when start of word is Romanized by k, t, c, or p </p>
</td></tr>
<tr> <td> <p> Consonant + vowel </p>
</td> <td> <p> 3 </p>
</td> <td> <p> Anywhere but start of word, anywhere except when preceding character is a small "tsu", or when start of word is Romanized by k, t, c, or p </p>
</td></tr>
<tr> <td> <p> Consonant + diphthong </p>
</td> <td> <p> 2 </p>
</td> <td> <p> Small "ya" and the like. Start of word or when start of word is Romanized by k, t, c, or p </p>
</td></tr>
<tr> <td> <p> Consonant + diphthong </p>
</td> <td> <p> 3 </p>
</td> <td> <p> Small "ya" and the like. Anywhere but start of word, anywhere except when preceding character is a small "tsu",  or when start of word is Romanized by k, t, c, or p </p>
</td></tr>
<tr> <td> <p> "n" sound </p>
</td> <td> <p> 1 </p>
</td> <td> <p> none </p>
</td></tr>
<tr> <td> <p> Long "-" sound </p>
</td> <td> <p> 1 </p>
</td> <td> <p> none </p>
</td></tr>
<tr> <td> <p> Assimilated "tsu" sound </p>
</td> <td> <p> 1 </p>
</td> <td> <p> none </p>
</td></tr>
</tbody></table>
<p> </p>
<hr/> <h3><a name="06-06"></a>26.8.6.6 Mask Registered Words</h3>
<p> <b>Function</b> </p>
<p> osVoiceMaskDictionary </p>
<p><i>Switch between recognizing words registered in the dictionary and eliminating words from recognition</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;s32 osVoiceMaskDictionary(OSVoiceHandle *hd, u8 *maskpattern, int size);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>hd</b> </dt><dd>Voice Recognition System control structure </dd><dt><b>maskpattern</b> </dt><dd>All words mask pattern </dd><dt><b>size</b> </dt><dd>Number of bytes in maskpattern </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceMaskDictionary</code>() function is for masking words registered in the Voice Recognition System. hd is the Voice Recognition System control structure. The Voice Recognition System must be initialized with the <code>osVoiceInit</code>() function before the <code>osVoiceMaskDictionary</code>() function is called. </p>
<p> Specify the word mask pattern in <b>maskpattern</b>. The mask data for all words are enumerated in maskpattern. The number of bytes in maskpattern is specified in size. In the mask data, one byte equals one word. A zero (0) indicates to mask (do not recognize a word) and a one (1) indicates not to mask (recognize a word). The word number (the number assigned the registered words in the order that they were registered) sequence in the mask data corresponds with the LSB to MSB sequence. In other words, bit 0 of the first byte corresponds with word No. 0, while bit 7 corresponds with word No. 7. If there are many words, prepare arrays for necessry number of bytes to create mask data. If the number of words is not a multiple of 8, put zeros (0) in the remaining most significant bits of the last byte of the mask data. If the <code>osVoiceMaskDictionary</code>() function has not been called, all of the words are unmasked. </p>
<p> The returned value is an error code. A 0 (zero) is returned when processing ends normally. If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> </p>
<p> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> </p>
<p> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> </p>
<p> There was no response from the Voice Recognition System. There may be a problem with the hardware. </p>
<p> <b>CONT_ERR_CONTRFAIL</b> </p>
<p> There was a data transmission failure. There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> </p>
<p> There is an error in the function call method or in the argument. This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> </p>
<hr/> <h3><a name="06-07"></a>26.8.6.7 Start Voice Recognition</h3>
<p> <b>Function</b> </p>
<p> <code>osVoiceStartReadData</code> </p>
<p><i>Start voice recognition by the Voice Recognition System</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;s32 osVoiceStartReadData(OSVoiceHandle *hd);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>hd</b> </dt><dd>Voice Recognition System control structure </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceStartReadData</code>() function is for starting recognition processing by the Voice Recognition System. Before starting voice recognition processing with the <code>osVoiceStartReadData</code>() function, the Voice Recognition System must be initialized with the <code>osVoiceInit</code>() function, the dictionary must be initialized with the <code>osVoiceClearDictionary</code>() function, and word registration must be performed with the <code>osVoiceSetWord</code>() function. Be absolutely sure to call the <code>osVoiceStartReadData</code>() function after calling these functions. </p>
<p> After calling the <code>osVoiceStartReadData</code>() function, recognition results can be obtained by calling the <code>osVoiceGetReadData</code>() function. In addition, once voice recognition has been started, call the <code>osVoiceStopReadData</code>() function to forcibly stop recognition. </p>
<p> The returned value is an error code. A 0 (zero) is returned when processing ends normally. If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> </p>
<p> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> </p>
<p> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> </p>
<p> There was no response from the Voice Recognition System. There may be a problem with the hardware. </p>
<p> <b>CONT_ERR_CONTRFAIL</b> </p>
<p> There was a data transmission failure. There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> </p>
<p> The voice recognition process attempted to start up, however, words were not registered properly in the dictionary with <code>osVoiceSetWord</code>(). There is an error in the function call method or in the argument. This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> </p>
<hr/> <h3><a name="06-08"></a>26.8.6.8 Get Recognition Result</h3>
<p> <b>Function</b> </p>
<p> <code>osVoiceGetReadData</code> </p>
<p><i>Get voice recognition result from the Voice Recognition System</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;s32 osVoiceGetReadData(OSVoiceHandle *hd, OSVoiceData *result);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>hd</b> </dt><dd>Voice Recognition System control structure </dd><dt>result </dt><dd>Recognition result </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceGetReadData</code>() function is for getting the recognition result from the Voice Recognition System. <b>hd</b> is the Voice Recognition System control structure. The Voice Recognition System must be initialized with the <code>osVoiceInit</code>() function before the <code>osVoiceGetReadData</code>() function is called. </p>
<p> The recognition result is stored in result of the OSVoiceData structure. The contents of the OSVoiceData structure are as follows: </p>
<pre>        typedef struct {&#10;                u16 warning; /* Warning */&#10;                u16 answer_num; /* Candidate number (0~5) */&#10;                u16 voice_level; /* Voice input level */&#10;                u16 voice_sn; /* Relative voice level */&#10;                u16 voice_time; /* Voice input time */&#10;                u16 answer[5]; /* Candidate word number */&#10;                u16 distance[5]; /* Distance value */&#10;        } OSVoiceData;&#10;</pre>
<p> The warning member variable of the OSVoiceData structure is the warning which pertains to the recognition result. The following bits are flagged when there is any problem with the recognition result. </p>
<table> <tbody><tr> <td> <p> <b>Warning Name</b> </p>
</td> <td> <p> <b>Value</b> </p>
</td> <td> <p> <b>Description</b> </p>
</td> <td> <p> <b>Conditions</b> </p>
</td></tr>
<tr> <td> <p> VOICE_WARN_TOO_SMALL </p>
</td> <td> <p> 0x0400 </p>
</td> <td> <p> Voice level is too low </p>
</td> <td> <p> 100 &lt; Voice Level &lt; 150 </p>
</td></tr>
<tr> <td> <p> VOICE_WARN_TOO_LARGE </p>
</td> <td> <p> 0x0800 </p>
</td> <td> <p> Voice level is too high </p>
</td> <td> <p> Voice Level &gt; 3500 </p>
</td></tr>
<tr> <td> <p> VOICE_WARN_NOT_FIT </p>
</td> <td> <p> 0x4000 </p>
</td> <td> <p> No words match recognition word </p>
</td> <td> <p> No. 1 Candidate Distance Value &gt; 1600 </p>
</td></tr>
<tr> <td> <p> VOICE_WARN_TOO_NOISY </p>
</td> <td> <p> 0x8000 </p>
</td> <td> <p> Too much ambient noise </p>
</td> <td> <p> Relative Voice Level =&lt; 400 </p>
</td></tr>
</tbody></table>
<p> The <code>answer_num</code> member variable is the number of valid candidates. This is the number of words judged by the Voice Recognition System being valid as candidates. It is a value from 0 to 5. If this is 0, there are no valid candidates. </p>
<p> The <code>voice_level</code> member variable is the level of the input voice. The greater the voice input, the larger this value is. </p>
<p> The <code>voice_sn</code> member variable is the relative level of the voice input to the noise input. </p>
<p> The <code>voice_time</code> member variable is the voice input time in ms units. </p>
<p> The <code>answer[]</code> member variable is the numbers of the words from the 1st candidate to the 5th candidate. The word numbers are always output from the 1st candidate to the 5th candidate, but those which are deemed by the Voice Recognition System to be valid are numbered as candidates from the first to number of words in <code>answer_num</code>. Normally, <code>answer[]</code> is a value 0 ~ 0x00ff, but if there are no suitable words, its value is 0x7fff. </p>
<p> The <code>distance[]</code> member variable is the distance value of the word from the 1st candidate to the 5th candidate. The more similar the word, the smaller this value is. </p>
<p> Before calling the <code>osVoiceGetReadData</code>() function, voice recognition processing must be started with the <code>osVoiceStartReadData</code>() function. </p>
<p> The returned value is an error code. A 0 (zero) is returned when processing ends normally. If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> </p>
<p> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> </p>
<p> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_NOT_READY</b> </p>
<p> Either no voice has been input, or results cannot be acquired for some reason, such as that processing is still underway, etc. Wait for a moment then try calling this function again. This error will occur if the status following execution of the <code>osVoiceStartReadData</code>() function is VOICE_STATUS_START, VOICE_STATUS_CANCEL, or VOICE_STATUS_BUSY. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> </p>
<p> There was no response from the Voice Recognition System. There may be a problem with the hardware. </p>
<p> <b>CONT_ERR_CONTRFAIL</b> </p>
<p> There was a data transmission failure. There is a problem with the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> </p>
<p> There is an error in the function call method or in the argument. This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> </p>
<hr/> <h3><a name="06-09"></a>26.8.6.9 Forcibly Stop Recognition Processing</h3>
<p> <b>Function</b> </p>
<p> <code>osVoiceStopReadData</code> </p>
<p><i>Forcibly stop voice recognition processing by the Voice Recognition System</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;s32 osVoiceStopReadData(OSVoiceHandle *hd);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>hd</b> </dt><dd>Voice Recognition System control structure </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceStopReadData</code>() function is for forcibly stopping recognition processing once recognition by the Voice Recognition System has been started. hd is the Voice Recognition System control structure. The Voice Recognition System must be initialized with the <code>osVoiceInit</code>() function before the <code>osVoiceStopReadData</code>() function is called. </p>
<p> The returned value is an error code. A 0 (zero) is returned when processing ends normally. If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> </p>
<p> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> </p>
<p> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> </p>
<p> There was no response from the Voice Recognition System. There may be a problem with the hardware. </p>
<p> <b>CONT_ERR_CONTRFAIL</b> </p>
<p> There was a data transmission failure. There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> </p>
<p> There is an error in the function call method or in the argument. This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> </p>
<hr/> <h3><a name="06-10"></a>26.8.6.10 Adjust Input Gain</h3>
<p> <b>Function</b> </p>
<p> <code>osVoiceControlGain</code> </p>
<p><i>Adjust the input gain of the Voice Recognition System</i></p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;s32 osVoiceControlGain(OSVoiceHandle *hd, s32 analog, s32 digital);&#10;</pre>
<p> <b>Arguments</b> </p>
<dl> <dt><b>hd</b> </dt><dd>Voice Recognition System control structure </dd><dt><b>analog</b> </dt><dd>Transmission system analog gain </dd><dt><b>digital</b> </dt><dd>Transmission system digital gain </dd></dl>
<p> <b>Description</b> </p>
<p> The <code>osVoiceControlGain</code>() function is for adjusting the gain of the input voice in the Voice Recognition System. The strength of the input voice signal can be changed by adjusting the gain. If the input voice is too strong, try decreasing the gain to decrease the voice level (normally, there is no particular need to change the gain). </p>
<p> <b>hd</b> is the Voice Recognition System control structure. The Voice Recognition System must be initialized with the <code>osVoiceInit</code>() function before the <code>osVoiceControlGain</code>() function is called. </p>
<p> <b>analog</b> is the analog gain of the transmission system. The analog gain is for adjusting the strength of the voice signal which is input from the microphone. The following values are available. </p>
<table> <tbody><tr> <td> <p> <b>analog</b> </p>
</td> <td> <p> <b>Transmission system analog gain</b> </p>
</td></tr>
<tr> <td> <p> 0 </p>
</td> <td> <p> 0 dB (default) </p>
</td></tr>
<tr> <td> <p> 1 </p>
</td> <td> <p> -3 dB </p>
</td></tr>
</tbody></table>
<p> <b>digital</b> is the digital gain of the transmission system. The digital gain is for adjusting the strength of the digital signal converted from the analog voice signal. The following values are available. </p>
<table> <tbody><tr> <td> <p> <b>digital</b> </p>
</td> <td> <p> <b>Transmission system digital gain</b> </p>
</td></tr>
<tr> <td> <p> 0 </p>
</td> <td> <p> 0 dB  (default) </p>
</td></tr>
<tr> <td> <p> 1 </p>
</td> <td> <p> -0.4 dB </p>
</td></tr>
<tr> <td> <p> 2 </p>
</td> <td> <p> -0.8 dB </p>
</td></tr>
<tr> <td> <p> 3 </p>
</td> <td> <p> -1.2 dB </p>
</td></tr>
<tr> <td> <p> 4 </p>
</td> <td> <p> -1.6 dB </p>
</td></tr>
<tr> <td> <p> 5 </p>
</td> <td> <p> -2.0 dB </p>
</td></tr>
<tr> <td> <p> 6 </p>
</td> <td> <p> -2.4 dB </p>
</td></tr>
<tr> <td> <p> 7 </p>
</td> <td> <p> -2.8 dB </p>
</td></tr>
</tbody></table>
<p> The returned value is an error code. A 0 (zero) is returned when processing ends normally. If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_INVALID</b> </p>
<p> There is an error in the function call method or in the argument. This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> </p>
<hr/> <h3><a name="07"></a>26.8.7 Examples Using Voice Recognition System Functions</h3>
<p> Typical methods of using the various Voice Recognition System functions are described below. Please see Figure 27-8-1 for illustrated procedure and flow chart. </p>
<p> Typically, there are 5 types of processing which are performed: </p>
<p> (1) Initialize the Voice Recognition System using the <code>osVoiceInit</code>() function<br/> (2) Initialize the registered word dictionary using the <code>osVoiceClearDictionary</code>() function<br/> (3) Register words to the registered word dictionary using the <code>osVoiceSetWord</code>() function<br/> (4) Start voice recognition using the <code>osVoiceStartReadData</code>() function<br/> (5) Acquire voice recognition results using the <code>osVoiceGetReadData</code>() function </p>
<p> Detailed descriptions of these 5 processes are given in <a href="#07-01">Section 26.8.7.1 "Flow of Voice Recognition Processing"</a>. Processing in which errors are returned as the return values for the various functions is explained in <a href="#07-02">Section 26.8.7.2 "Error Processing"</a>. </p>
<p> </p>
<hr/> <h3><a name="07-01"></a>26.8.7.1 Flow of Voice Recognition Processing</h3>
<p> <b>(1) Voice Recognition System Initialization Processing</b> </p>
<p> The <code>osVoiceInit</code>() function is called in the processing here. The <code>osVoiceInit</code>() function initializes the Voice Recognition System. </p>
<p> It is recommended that you first check what is connected to which port prior to initialization because standard controllers,etc., other than the Voice Recognition System may be inserted into the controller ports as well. This check can be accomplished with the <code>osContStartQuery</code>() function and the <code>osContGetQuery</code>() function. The Voice Recognition System is connected if the value of the member variable errno of the OSContStatus structure is 0 (zero), and if the AND (logical product) of the value for type and CONT_TYPE_MASK is CONT_TYPE_VOICE. </p>
<p> <b>(2) Initialize Registered Word Dictionary</b> </p>
<p> The <code>osVoiceClearDictionary</code>() function is called in the processing here. The <code>osVoiceClearDictionary</code>() function initializes the registered word dictionary. Initialize the dictionary before registering words using the <code>osVoiceSetWord</code>() function. </p>
<p> <b>(3) Register Words to Registered Word Dictionary</b> </p>
<p> The <code>osVoiceSetWord</code>() function is called in the processing here. The <code>osVoiceSetWord</code>() function registers words which are to be registered in the registered word dictionary. Since calling the <code>osVoiceSetWord</code>() function once registers one word, execute <code>osVoiceSetWord</code>() multiple times to register multiple words. The number of words registered must match the number set by the <code>osVoiceClearDictionary</code>() function. Please note that an error (CONT_ERR_INVALID) will be generated when the <code>osVoiceStartReadData</code>() function is executed if the number of words registered is greater than or less than the specified number of words. </p>
<p> <b>(4) Start Voice Recognition</b> </p>
<p> The <code>osVoiceStartReadData</code>() function is called in the processing here. The <code>osVoiceStartReadData</code>() function is for starting voice recognition processing. After <code>osVoiceStartReadData</code>() has been called, the recognition results can be acquired by calling <code>osVoiceGetReadData</code>(). In addition, call <code>osVoiceStopReadData</code>() to forcibly stop recognition after voice recognition has been started. </p>
<p> <b>(5) Acquire Recognition Results</b> </p>
<p> The <code>osVoiceGetReadData</code>() function is called in the processing here. The <code>osVoiceGetReadData</code>() function is for acquiring recognition results. The recognition results are stored in the OSVoiceData structure. Refer to the following example for the method of acquiring a recognized word from the data in the OSVoiceData structure. Please refer to <a href="#06-08">Section 26.8.6.8 "Get Recognition Result"</a> for details on the OSVoiceData structure. </p>
<ul> <li>Registered words are stored in a character string matrix. The word numbers of the registered words are 0, 1, 2, ... from the top of the matrix. </li></ul>
<p> </p>
<blockquote> <pre>u8 *registration_word[] = {&#10;  "Yakiniku",&#10;  "Mario",&#10;      .&#10;      .&#10;      .&#10;  "Pikachu"&#10;};&#10;</pre>
</blockquote> <ul> <li>Define OSVoiceData structure variable as follows. </li></ul>
<blockquote> <pre>OSVoiceData result;&#10;</pre>
</blockquote> <ul> <li>The word group prepared in 1) is registered in the dictionary in order from the top of the matrix, and voice recognition is started. The results are stored in result by acquiring the recognition results. </li></ul>
<ul> <li>The numbers of the registered words closest to the word which has been recognized are stored in the member variables answer[0]~[4] of result in order of the smallest distance value (in order of similarity). When the word most similar to the recognized word has been acquired, it can be obtained in registration_word[result.answer[0]]. However, if result.answer_num is 0, there were no valid candidates. In this case, processing is repeated from recognition result acquisition. </li></ul>
<p> </p>
<p> To continue recognition processing again after the voice has been detected again, repeat processing from (4). </p>
<p> In order to rapidly respond to voice input from the user, you may call the <code>osVoiceGetReadData</code>() function every frame to check for voice input from the user. </p>
<p> </p>
<hr/> <h3><a name="07-02"></a>26.8.7.2 Error Processing</h3>
<p> Perform the processing shown below when an error is returned upon execution of the various functions. </p>
<p> If one of the five errors CONT_ERR_NO_CONTROLLER, CONT_ERR_DEVICE, CONT_ERR_CONTRFAIL, CONT_ERR_VOICE_NO_RESPONSE, or CONT_ERR_INVALID occurs when any of the various functions is executed, display a message and repeat processing starting from (1). Since the two errors CONT_ERR_VOICE_NO_RESPONSE and CONT_ERR_INVALID are errors which are due to software or hardware failures or bugs, they will not normally occur. </p>
<p> If the CONT_ERR_VOICE_WORD error occurs when executing the <code>osVoiceSetWord</code>() function, the word that was being registered at the time contains improper characters. Re-register the proper word. </p>
<p> If the CONT_ERR_VOICE_MEMORY error occurs when executing the <code>osVoiceSetWord</code>() function, the dictionary has overflowed memory and no more words can be registered. However, even if the number of registered words is less than the number which was set by the  <code>osVoiceClearDictionary</code>()function in this case, recognition processing can still be performed from (4) on. Consequently, when this error occurs, store the number of words registered up to that point as the number of registered words and shift to the processing at (4). To repeat registration, redo processing from (2). </p>
<p> If the CONT_ERR_NOT_READY error is returned during execution of the <code>osVoiceGetReadData</code>() function, either no voice has been input or recognition processing is still underway. Wait a moment and retry the <code>osVoiceGetReadData</code>() function. </p>
<p> You may also refer to the sample program "voice" which uses Voice Recognition System functions. It is stored under the /usr/src/PR/demos/ directory. </p>
<p> <img alt="v52-f26-08-05.gif" src="figures/v52-f26-08-05.gif"/> </p>
<p> </p>
<hr/> <h3><a name="08"></a>26.8.8 Precautions</h3>
<p> <b>(1) Recognition Accuracy</b> </p>
<p> The Voice Recognition System performs pattern characteristic extraction in syllable units to recognize one word. Because of this, there are cases in which recognition accuracy may be slightly inferior to characteristic extraction in word units. Since instances may arise in which the input voice cannot be recognized and the user is prompted to re-input, be particularly careful when real-time responses are required, as during an action game. In these cases, take measures so as to avoid mis-recognition, such as keeping the number of registered words low, or registering only words whose pronunciations are completely different. </p>
<p> For example, keep the words which are registered in the dictionary at that time low, or mask those words registered in the dictionary which are not needed, so that the user selects from the restricted vocabulary. Thus, the recognition success rate becomes very high since recognition is performed only from a limited small number of words. </p>
<p> <img alt="f26-08-06.gif" src="figures/f26-08-06.gif"/> </p>
<p> <b>(2) To Change to a New Recognized Word During Recognition Processing</b> </p>
<p> To newly register a recognized word when the <code>osVoiceStartReadData</code>() function has been called and recognition processing is being executed, be sure to temporarily interrupt recognition processing with the <code>osVoiceStopReadData</code>() function. Then repeat the <code>osVoiceClearDictionary</code>() function. </p>
<p> <b>(3) Registration to Recognized Word Dictionary</b> </p>
<p> Do not register words in the dictionary which contain invalid character combinations which would return an error when entered to the <code>osVoiceCheckWord</code>() function. There are instances in which an error will not be returned and operation of the software will become unstable if the specific character combinations shown below are entered in the dictionary. </p>
<table> <tbody><tr><td> <img alt="v52-t26-08-04.gif" src="figures/v52-t26-08-04.gif"/></td></tr>
</tbody></table>
<p> <b>(4) Precautions During Voice Input</b> </p>
<p> Depending on the words registered in the dictionary, valid word candidates may be output simply by coughing or breathing into the microphone. Because of this, limit the acceptance of voice input to when a controller button is being pressed, or the like, so as to avoid erroneous recognition. There may also be cases in which the Voice Recognition System is unable to complete preparation to accept voice input when voice input is performed at the same time that the button is pressed. In this case, you may perform the following procedure. </p>
<p> </p>
<p> <img alt="f26-08-07.gif" src="figures/f26-08-07.gif"/> </p>
<p> <b>(5) Voice Input Gain Adjustment</b> </p>
<p> Since the voice detection threshold value is determined by the strength of the input signal at the time that recognition processing is started, there are instances when the voice level is high (when voice recognition is started) in which the threshold value becomes high, making it difficult to detect voice input. If this occurs, try decreasing the gain to lower the voice level. Do not change the gain during the game except when it can be assumed that there will be unexpectedly high voice input levels at the start of recognition. </p>
<p> <b>(6) Precautions Regarding Warnings</b> </p>
<p> The warnings which are returned to the warning member variable of the OSVoiceData structure represent the reliability of the recognition results, but do not indicate a serious failure as an error. For instance, even if valid candidates are returned to the <code>answer[]</code> member variable, VOICE_WARN_NOT_FIT (word is not among the recognized words) may be returned as a warning. This will occur when the <code>distance[0]</code> member variable, which expresses the distance value of the No. 1 candidate word, is a value 1600 or greater, even though the <code>answer_num</code> member variable, which expresses the number of valid candidates, returns a value of 1 or more. In this case, the judgment priority for the two member variables depends on the application, but the warning essentially can be ignored. Use of the warning results is up to the discretion of the person creating the application. </p>
<p> </p>
</div>
