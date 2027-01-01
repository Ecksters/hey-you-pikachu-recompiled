# Nintendo 64 programming manual §26.8

[Archive](README.md) · [Original page](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro26/26-08.html)

<div> <table><tbody><tr><td></td> <td> </td> <td></td></tr>
</tbody></table>
<p> <b>Voice Recognition System</b> </p>
<p> <a name="01"></a> <b>Voice Recognition System Definition</b> <br/> The Voice Recognition System is a peripheral device for the N64 which makes it possible for words spoken by the user to be recognized during an N64 game.  To use the system, insert the plug on the Voice Recognition Unit into the N64 controller port, thereby connecting the special microphone on the Voice Recognition Unit.  This makes it possible to make the characters in the game move and respond by voice in addition to the conventional controller-only interface.  This allows the game to proceed with a more "present" feel, for instance, allowing the player to give verbal commands which put secondary characters into action, while moving the main character with the controller. </p>
<p> <a name="02"></a> <b>Features of the Voice Recognition System</b> <br/> The main features of the Voice Recognition System are shown below. </p>
<p> <b>Table 1</b>  Main Features of the Voice Recognition System <br/> <table> <tbody><tr> <td><b>Item</b></td> <td><b>Function</b></td> </tr>
<tr> <td>Voice recognition format</td> <td>Semisyllabic voice recognition system</td></tr>
<tr> <td>Language recognized</td> <td>Japanese words (delineates one word by a 0.4 second silence after pronunciation is completed)</td></tr>
<tr> <td>Speakers recognized</td> <td>Any speaker (speaker needs no specific prior training) Maximum registered words	Maximum 255 words (about 80 words at 5 syllables per word)</td></tr>
<tr> <td>Characters per word</td> <td>Maximum 17 characters</td></tr>
<tr> <td>Text registration method</td> <td>Enter using shift-JIS code </td></tr>
<tr> <td>Maximum pronunciation length</td> <td>About 10 seconds (any sound in excess of the maximum pronunciation length is processed as noise)</td></tr>
<tr> <td>Recognition result output method</td> <td>Words closest to voice input are output ranked 1<sup>st</sup> ~ 5<sup>th</sup></td></tr>
</tbody></table>
</p>
<p> <a name="03"></a> <b>Voice Recognition System Configuration</b> <br/> The Voice Recognition System configuration is shown below.  The system used by inserting the plug on the Voice Recognition Unit into the N64 controller port, thereby connecting the special microphone on the Voice Recognition Unit.  Since power is supplied by the N64, batteries are not needed. </p>
<p> </p>
<p> <b>Figure 26.8.1</b>  Voice Recognition System Hardware Configuration Diagram </p>
<p> <table> <tbody><tr><td> <img alt="f26-08-01.gif" src="figures/f26-08-01.gif"/></td></tr>
</tbody></table>
</p>
<p> <a name="04"></a> <b>Voice Recognition Structure</b> <br/> Words to be recognized by the Voice Recognition System are placed in a registered word dictionary.  Words can be freely registered in the registered word dictionary from the program side. The words which are determined to match closest to the voice input, are output from among these registered words.  The Voice Recognition structure is shown in the figure below. A description of each step follows. </p>
<p> <a name="04.1"></a> <b>Figure 26.8.2</b>  Voice Recognition Structure </p>
<p> <table> <tbody><tr><td> <img alt="f26-08-02.gif" src="figures/f26-08-02.gif"/></td></tr>
</tbody></table>
</p>
<p> </p>
<ol> <li>Registration of word data to dictionary <br/> Input the words that are to be recognized using the SJIS code.  The words which have been input are converted to the format necessary for voice recognition processing and registered in the dictionary. <p> </p>
</li><li>Voice input <br/>	The user�s voice is input via the special microphone connected to the Voice Recognition System.  The input voice is then converted into the format necessary for voice recognition processing. <p> </p>
</li><li>Comparison between input voice pattern and registered words <br/>The voice input is compared with the patterns of the words registered in the dictionary and a distance value (a numeric value expressing how different the voice input is from the word to which it is being compared) is computed. <p> </p>
</li><li>Output of similar word ranking <br/>The words from among those words registered in the dictionary with the smallest distance values are output ranked in order from 1<sup>st</sup> to 5<sup>th</sup> place. </li></ol>
<p> <a name="04.2"> <b>Status When Voice Recognition is Running</b> <br/> Changes in status while voice recognition is running are explained below.  There are 5 command statuses during voice recognition execution. </a></p>
<p><a name="04.2"> <table> <tbody><tr> <td><ol><li>Stop/End</li></ol>
</td> <td>(VOICE_STATUS_READY)</td></tr>
<tr> <td><ol><li>Voice Undetected</li></ol>
</td> <td>(VOICE_STATUS_START)</td></tr>
<tr> <td><ol><li>Cancel</li></ol>
</td> <td>(VOICE_STATUS_CANCEL)</td></tr>
<tr> <td><ol><li>Detected/Detecting</li></ol>
</td> <td>(VOICE_STATUS_BUSY)</td></tr>
<tr> <td><ol><li>End Recognition Processing</li></ol>
</td> <td>(VOICE_STATUS_END)</td></tr>
</tbody></table>
</a></p>
<p><a name="04.2"> The processing flow is shown in the figure below. A description of each step follows. </a></p>
<p><a name="04.2"> <b>Figure 26.8.3</b>  Voice Recognition Processing Flow Chart </a></p>
<p><a name="04.2"> <table> <tbody><tr><td> <img alt="f26-08-03.gif" src="figures/f26-08-03.gif"/></td></tr>
</tbody></table>
</a></p>
<p><a name="04.2"> </a></p>
<ol><a name="04.2"> <li>Status is VOICE_STATUS_READY when voice recognition processing is not being performed. <p> </p>
</li><li>If a voice is not detected after the Start Voice Recognition command has been executed, the status switches to VOICE_STATUS_START. <p> </p>
</li><li>If a noise is input for a short time which cannot be recognized as a word, the status switches to VOICE_STATUS_CANCEL.  VOICE_STATUS_CANCEL is the same condition as VOICE_STATUS_START, in which some noise or voice input can be accepted. <p> </p>
</li><li>When a voice is detected and recognition processing is executed, the status switches to VOICE_STATUS_BUSY. <p> </p>
</li><li>A lapse of 0.4 seconds after voice input is seen as the end of voice input. Recognition processing is terminated, and the status switches to VOICE_STATUS_END. <p> </p>
</li><li>After switching to VOICE_STATUS_END, the status returns to VOICE_STATUS_READY after several µ seconds have lapsed. </li></a></ol>
<a name="04.2"> <p> When the status moves from VOICE_STATUS_END to VOICE_STATUS_READY, the Get Recognition Results command can be executed.  If the Get Recognition Results command is executed while the status is VOICE_STATUS_END, the status will switch to VOICE_STATUS_READY after completion of the Get Recognition Results command.  Once the status has switched to VOICE_STATUS_READY, the next Start Recognition command can be executed. </p>
</a><p><a name="04.2"> The variable which indicates the current status is stored in the voice recognition system control structure. Please see </a><a href="#06.1">Section 26.8.6.1, "Initialization Function,"</a> for details. </p>
<p> <a name="05"></a> <b>Assembling the Voice Recognition System Program</b> <br/> Following is a simple example of the flow of a program for performing voice recognition. </p>
<p> <a name="05.1"></a> First, initialize the Voice Recognition System. Next, initialize the registered word dictionary and register the words to be recognized.  Once word registration is completed, the program moves to voice recognition processing.  By starting voice recognition, voice input from the microphone can be acquired as words. Execute the Get Voice Recognition Results function to acquire a word. </p>
<p> The library functions for the Voice Recognition System which perform processing at each step of the flow are explained in <a href="#06">Section 26.8.6, "Voice Recognition System Function Specifications."</a> Detailed programming procedures, including error branching, etc., are explained in <a href="#07">Section 26.8.7, "Examples Using Voice Recognition System Functions."</a> </p>
<p> <b>Figure 26.8.4</b>  Assembling the Voice Recognition System Program </p>
<p> <table> <tbody><tr><td> <img alt="f26-08-04.gif" src="figures/f26-08-04.gif"/></td></tr>
</tbody></table>
</p>
<p> <a name="06"></a> <b>Voice Recognition System Function Specifications</b> <br/> The library functions used when the Voice Recognition System is handled by an N64 program are explained below. There are a total of 10 Voice Recognition System-related functions. </p>
<p> <table> <tbody><tr> <td><ol><li>Initialize Voice Recognition System</li></ol>
</td> <td><a href="#osVoiceInit()">osVoiceInit()</a> function</td></tr>
<tr> <td><ol><li>Initialize Registered Word Dictionary 	</li></ol>
</td> <td><a href="#osVoiceClearDictionary()">osVoiceClearDictionary()</a> function</td></tr>
<tr> <td><ol><li>Register Words into Dictionary</li></ol>
</td> <td><a href="#osVoiceSetWord()">osVoiceSetWord()</a> function</td></tr>
<tr> <td><ol><li>Check Registerable Words</li></ol>
</td> <td><a href="#osVoiceCheckWord()">osVoiceCheckWord()</a> function</td> </tr>
<tr> <td><ol><li>Count Semisyllables in Word</li></ol>
</td> <td><a href="#osVoiceCountSyllables()">osVoiceCountSyllables()</a> function</td></tr>
<tr> <td><ol><li>Mask Registered Words</li></ol>
</td> <td><a href="#osVoiceMaskDictionary()">osVoiceMaskDictionary()</a> function</td></tr>
<tr> <td><ol><li>Start Voice Recognition</li></ol>
</td> <td><a href="#osVoiceStartReadData()">osVoiceStartReadData()</a> function</td></tr>
<tr> <td><ol><li>Acquire Registration Results</li></ol>
</td> <td><a href="#osVoiceGetReadData()">osVoiceGetReadData()</a> function</td> </tr>
<tr> <td><ol><li>Forcibly Stop Recognition Processing</li></ol>
</td> <td><a href="#osVoiceStopReadData()">osVoiceStopReadData()</a>  function</td> </tr>
<tr> <td><ol><li>Adjust Input Gain</li></ol>
</td> <td><a href="#osVoiceControlGain()">osVoiceControlGain()</a>  function</td></tr>
</tbody></table>
</p>
<p> <a name="06.1"></a> <a name="osVoiceInit()"></a> <b>Initialization Function � osVoiceInit( )</b> <br/> Initialize Voice Recognition System control structure and hardware </p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceInit(OSMesgQueue *siMessageQ, OSVoiceHandle *hd, int channel); &#10;&#10;SiMessageQ	:Message queue initialized in connection &#10;with OS_EVENT_SI&#10;hd :Voice Recognition System control structure&#10;channel	:Controller channel number&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceInit() function initializes the Voice Recognition System.  It initializes both the hardware and the Voice Recognition System control structure.  Consequently, there is no need to initialize the hd structure on the application side.  Call this function first when using the Voice Recognition System. </p>
<p> It is recommended that you check to see which device is connected to a particular port prior to initialization. Standard controllers and  peripheral devices other than the Voice Recognition System may be inserted into the controller ports as well.  This check can be accomplished with the osContStartQuery() function and the osContGetQuery() function.  The Voice Recognition System is connected if the value of the member variable "errno" of the OSContStatus structure is 0 (zero), and if the AND (logical product) of the value for type and CONT_TYPE_MASK is CONT_TYPE_VOICE. </p>
<p> <b>siMessageQ</b> is the message queue initialized in connection with OS_EVENT_SI.  Please refer to the osSetEventMesg() function in the <i>"N64 Function Reference Manual,"</i> regarding how to establish this connection. </p>
<p> <b>channel</b> is the channel number of the controller port to which the Voice Recognition Unit is connected.  It is a value 0~3. </p>
<p> The Voice Recognition System control structure OSVoiceHandle is configured as follows. </p>
<pre>typedef struct {&#10;   OSMesgQueue	*__mq;		/* SI message queue */&#10;   int			__channel;	/* Controller port No. */&#10;   s32			__mode;	/* Used within the OS */&#10;   u8			cmd_status;	/* Command status */&#10;} OSVoiceHandle;&#10;</pre>
<p> Do not change the values of these various members in the application.  In addition, the only member variable which is referred to and which has any meaning is cmd_status. The member variables other than cmd_status are used by the system and therefore do not need to be referred to by the application. </p>
<p> The member variable "cmd_status" indicates the voice recognition command status. When the voice recognition command status is checked within the <a href="#osVoiceGetReadData()">osVoiceGetReadData()</a> function�s voice recognition library, that value is kept in cmd_status.  The following values can be handled by cmd_status.  Please see <a href="#04.2">Section 26.8.4.2, "Status When Voice Recognition is Running,"</a> for details on each status. </p>
<p> <b>Table 26-2</b>  Values Handled by cmd_status <table> <tbody><tr><td><b>Definition Name</b></td> <td><b>Value</b></td> <td><b>Description</b></td></tr>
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
<p> <a name="06.2"></a> <a name="osVoiceClearDictionary()"></a> <b>Initialize Registered Word Dictionary Function � osVoiceClearDictionary( )</b> <br/> Initialize Voice Recognition System word registration dictionary </p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceClearDictionary(OSVoiceHandle *hd, us words);&#10;&#10;hd		: Voice Recognition System control structure&#10;words	: Number of words registered&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceClearDictionary() function initializes the registered word dictionary for the Voice Recognition System.  The dictionary is initialized so that the specified number of words can be registered in the dictionary.  Words cannot be registered with the <a href="#osVoiceSetWord()">osVoiceSetWord</a> before the dictionary is initialized with the osVoiceClearDictionary() function. </p>
<p> <b>hd</b> is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="#osVoiceInit()">osVoiceInit()</a> function before the osVoiceClearDictionary() function is called.  The number of words to be registered is specified in words.  1~255 words can be registered in the dictionary. </p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <a name="06.3"></a> <a name="osVoiceSetWord()"></a> <b>Register Words into Dictionary Function � osVoiceSetWord( )</b> <br/> Register words to the Voice Recognition System dictionary </p>
<p> <b>Syntax</b> </p>
<pre>	#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceSetWord(OSVoiceHandle *hd, u8 *word) &#10;&#10;hd		:  Voice Recognition System control structure&#10;word		:  Word to be registered&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceSetWord() function is for registering words in the Voice Recognition System dictionary.  hd is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="#osVoiceInit()">osVoiceInit()</a> function before the osVoiceSetWord() function is called. </p>
<p> The word (SJIS) to be registered is specified in "word."  The word can be up to 17 characters long. Since calling the osVoiceSetWord() function once registers one word, execute osVoiceSetWord() multiple times to register multiple words.  The number of words registered must match the number set by the <a href="#osVoiceClearDictionary()">osVoiceClearDictionary()</a> function.  Please note that an error will be generated when the <a href="#osVoiceStartReadData()">osVoiceStartReadData()</a> function is executed, if the number of words registered is greater than or less than the specified number of words. </p>
<p> The maximum number of words which can be registered in the dictionary is about 80 words, assuming 5 syllables per word.  Therefore, while the maximum number of words which can be registered is set at 255, if there are several syllables per word, the dictionary may subsequently overflow the memory.  In this case, voice recognition can be executed without an error being caused by the osVoiceStartReadData() function even if the number of registered words is less than the number set by the <a href="#osVoiceClearDictionary()">osVoiceClearDictionary()</a> function. </p>
<p> The characters which can be registered and their codes are shown in the table below. </p>
<p> <b>Table 3</b>  Registerable Characters and Their Codes <br/> <table> <tbody><tr><td> <img alt="t26-08-01.gif" src="figures/t26-08-01.gif"/></td></tr>
</tbody></table>
</p>
<p> In addition, the following restrictions apply to character combinations when registering words.  Use the <a href="#osVoiceCheckWord()">osVoiceCheckWord()</a> function to check whether or not the word that you are trying to register can be registered in the Voice Recognition System.  Use this in the case of game applications in which registered words will be input during debugging or by the game player. </p>
<p> <b>Table 4</b>  Restrictions Table #1 <br/> <table> <tbody><tr><td><b>Usage</b> </td><td><b>Character</b></td></tr>
<tr> <td>No limitation on use</td> <td><img alt="t26-08-02.1.gif" src="figures/t26-08-02.1.gif"/></td> </tr>
<tr> <td>Can be used only after specified characters <br/>(Combinable characters)</td> <td><img alt="t26-08-02.2.gif" src="figures/t26-08-02.2.gif"/></td> </tr>
<tr> <td>Cannot be used at the beginning of a word</td> <td><img alt="t26-08-02.3.gif" src="figures/t26-08-02.3.gif"/></td> </tr>
<tr> <td>Cannot be used at the end of a word</td> <td><img alt="t26-08-02.4.gif" src="figures/t26-08-02.4.gif"/></td> </tr>
<tr> <td>Cannot be used in front of "�"</td> <td><img alt="t26-08-02.5.gif" src="figures/t26-08-02.5.gif"/></td> </tr>
<tr> <td>Cannot be used after "tsu" or "tsu"</td> <td><img alt="t26-08-02.6.gif" src="figures/t26-08-02.6.gif"/></td> </tr>
<tr><td>Combinations which cannot be used</td> <td><img alt="t26-08-02.7.gif" src="figures/t26-08-02.7.gif"/></td></tr>
</tbody></table>
</p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly. Write your program so that this error does not occur when development is completed. </p>
<p> <b>CONT_ERR_VOICE_WORD</b> <br/> A word containing improper characters has been registered.  The set word is invalidated and the word number is not incremented.  Execute the <a href="#osVoiceSetWord()">osVoiceSetWord()</a> function to register a proper word. </p>
<p> <b>CONT_ERR_VOICE_MEMORY</b> <br/> Dictionary memory overflow.  However, if the recognition command is executed in this condition, normal recognition processing can be performed even if the number of words which have been set is less than the number of words set by the <a href="#osVoiceClearDictionary()">osVoiceClearDictionary()</a> function.  When this error is generated, manage the number of words actually set on the application side. </p>
<p> <a name="06.4"></a><a name="osVoiceCheckWord()"></a> <b>Check Registerable Words Function � osVoiceCheckWord( )</b> <br/> Check whether or not a word can be registered in the dictionary. </p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceCheckWord(u8 *word); &#10;&#10;word		:  Word to be registered&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceCheckWord() function is for checking whether or not a specified word can be registered in the Voice Recognition System.  Use this when the words to be registered will be input during debugging or by the game player. </p>
<p> "word" specifies the word (SJIS) to be registered.  An error will be returned if a word is specified which contains a character combination which does not satisfy the conditions listed in the table below. </p>
<p> <b>Table 5</b>  Restrictions Table #2 <br/> <table> <tbody><tr><td><b>Usage</b></td> <td><b>Character</b></td></tr>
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
<p> <a name="06.5"></a> <a name="osVoiceCountSyllables()"></a> <b>Count Semisyllables in Word Function � osVoiceCountSyllables( )</b> <br/> Count the number of semisyllables in a word </p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;&#10;void osVoiceCountSyllables(u8 *word, u32 *syllable); &#10;&#10;word		:  Word to be registered&#10;syllable		:  Number of semisyllables in word (Number of syllables     times two)&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceCountSyllables() function is for calculating how many syllables there are when registering a specific word in the Voice Recognition System.  By using this function, you can later determine how many words can be registered in the dictionary.  It is convenient to use the function during debugging or when asking the game player to input registered words. </p>
<p> "word" specifies the word (SJIS) to registered.  The number of semisyllables resulting from the calculation is substituted for *syllables. </p>
<p> The total number of semisyllables which can be registered in the Voice Recognition System dictionary is 880 (440 syllables).  If more than this are registered with the osVoiceSetWord() function, a CONT_ERR_VOICE_MEMORY error will occur. </p>
<p> The number of semisyllables is calculated as follows.  One semisyllable per word must be added as an offset value. </p>
<p> </p>
<p> <b>Table 6</b>  Calculating Semisyllables <br/> <table> <tbody><tr> <td><b>Type of Syllable</b></td> <td><b>Number of Semisyllables</b></td> <td><b>Conditions</b></td> </tr>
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
<p> <a name="06.6"></a> <a name="osVoiceMaskDictionary()"></a> <b>Mask Registered Words Function � osVoiceMaskDictionary( )</b> <br/> Switch between recognizing words registered in the dictionary and eliminating words from recognition </p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceMaskDictionary(OSVoiceHandle *hd, u8 *maskpattern, int      size); &#10;&#10;hd		:  Voice Recognition System control structure&#10;maskpattern	:  All words mask pattern&#10;size		:  Number of bytes in maskpattern&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceMaskDictionary() function is for masking words registered in the Voice Recognition System. </p>
<p> <b>hd</b> is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="#osVoiceInit()">osVoiceInit()</a> function before the osVoiceMaskDictionary() function is called. </p>
<p> Specify the word mask pattern in maskpattern.  The mask data for all words are enumerated in maskpattern.  The number of bytes in maskpattern is specified in size.  In the mask data, one byte equals one word.  A zero (0) indicates to mask (do not recognize a word) and a one (1) indicates not to mask (recognize a word).  The word number (the number assigned the registered words in the order that they were registered) sequence in the mask data corresponds with the LSB to MSB sequence.  In other words,  bit 0 of the first byte corresponds with word No. 0, while bit 7 corresponds with word No. 7. If the number of words is not a multiple of 8, put zeros (0) in the remaining most significant bits of the last byte of the mask data. </p>
<p> If the osVoiceMaskDictionary() function has not been called, all of the words are unmasked. </p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <a name="06.7"></a> <a name="osVoiceStartReadData()"></a> <b>Start Voice Recognition Function � osVoiceStartReadData( )</b> <br/> Start voice recognition by the Voice Recognition System </p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceStartReadData(OSVoiceHandle *hd); &#10;&#10;hd		:  Voice Recognition System control structure&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceStartReadData() function is for starting recognition processing by the Voice Recognition System.  Before starting voice recognition processing with the osVoiceStartReadData() function, the Voice Recognition System must be initialized with the <a href="#osVoiceInit()">osVoiceInit()</a> function, the dictionary must be initialized with the osVoiceClearDictionary() function, and word registration must be performed with the <a href="#osVoiceSetWord()">osVoiceSetWord()</a> function.  Be absolutely sure to call the osVoiceStartReadData() function after calling these functions. </p>
<p> After calling the osVoiceStartReadData() function, recognition results can be obtained by calling the <a href="#osVoiceGetReadData()">osVoiceGetReadData()</a> function.  In addition, once voice recognition has been started, call the <a href="#osVoiceStopReadData()">osVoiceStopReadData()</a> function to forcibly stop recognition. </p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <a name="06.8"></a> <a name="osVoiceGetReadData()"></a> <b>Get Recognition Result Function � osVoiceGetReadData( )</b> <br/> Get voice recognition result from the Voice Recognition System </p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceGetReadData(OSVoiceHandle *hd, OSVoiceData *result); &#10;&#10;hd		:  Voice Recognition System control structure&#10;result		:  Recognition result&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceGetReadData() function is for getting the recognition result from the Voice Recognition System.  hd is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="#osVoiceInit()">osVoiceInit()</a> function before the osVoiceGetReadData() function is called. </p>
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
<p> Before calling the <a href="#osVoiceGetReadData()">osVoiceGetReadData()</a> function, voice recognition processing must be started with the <a href="#osVoiceStartReadData()">osVoiceStartReadData()</a> function. </p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_NOT_READY</b> <br/> Either no voice has been input, or results cannot be acquired for some reason, such as that processing is still underway, etc.  Wait for a moment then try calling this function again.  This error will occur if the status following execution of the osVoiceStartReadData() function is any of VOICE_STATUS_START, VOICE_STATUS_CANCEL, or VOICE_STATUS_BUSY. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <a name="06.9"></a> <a name="osVoiceStopReadData()"></a> <b>Forcibly Stop Recognition Processing Function - osVoiceStopReadData( )</b> <br/> Forcibly stop voice recognition processing by the Voice Recognition System </p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceStopReadData(OSVoiceHandle *hd); &#10;&#10;hd		:  Voice Recognition System control structure&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceStopReadData() function is for forcibly stopping recognition processing once recognition by the Voice Recognition System has been started.  hd is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="#osVoiceInit()">osVoiceInit()</a> function before the <a href="#osVoiceMaskDictionary()">osVoiceMaskDictionary()</a> function is called. </p>
<p> The returned value is an error code.  A 0 (zero) is returned when processing ends normally.  If an error occurs, this function has the following error codes. </p>
<p> <b>CONT_ERR_NO_CONTROLLER</b> <br/> Nothing is connected to the controller port. </p>
<p> <b>CONT_ERR_DEVICE</b> <br/> Something other than the Voice Recognition System is connected to the controller port. </p>
<p> <b>CONT_ERR_VOICE_NO_RESPONSE</b> <br/> There was no response from the Voice Recognition System.  There may be a problem with the hardware. </p>
<p> <b>CONT_ERRO_CONTRFAIL</b> <br/> There was a data transmission failure.  There is a problem in the Voice Recognition System connection. </p>
<p> <b>CONT_ERR_INVALID</b> <br/> There is an error in the function call method or in the argument.  This error will not occur if the function is being used correctly.  Write your program so that this error does not occur when development is completed. </p>
<p> <a name="06.10"></a> <a name="osVoiceControlGain()"></a> <b>Adjust Input Gain Function � osVoiceControlGain( )</b> <br/> Adjust the input gain of the Voice Recognition System </p>
<p> <b>Syntax</b> </p>
<pre>#include &lt;ultra64.h&gt;&#10;&#10;s32 osVoiceControlGain(OSVoiceHandle *hd, s32 analog, s32 digital); &#10;&#10;hd		:  Voice Recognition System control structure&#10;analog		:  Transmission system analog gain&#10;digital		:  Transmission system digital gain&#10;</pre>
<p> <b>Description</b> <br/> The osVoiceControlGain() function is for adjusting the gain of the input voice in the Voice Recognition System.  The strength of the input voice signal can be changed by adjusting the gain.  If the input voice is too strong, try decreasing the gain to decrease the voice level (normally, there is no particular need to change the gain). </p>
<p> <b>hd</b> is the Voice Recognition System control structure.  The Voice Recognition System must be initialized with the <a href="#osVoiceInit()">osVoiceInit()</a> function before the <a href="#osVoiceMaskDictionary()">osVoiceMaskDictionary()</a> function is called. </p>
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
<p> <br/> <a name="07"></a> <b>Examples Using Voice Recognition System Functions</b> </p>
<p> Typical methods of using the various Voice Recognition System functions are described below. Please see <a href="#fig26-26">Figure 26.8.5, "Voice Recognition Processing Flow Chart,"</a> for additional details. </p>
<p> Typically, there are 5 types of processing which are performed: </p>
<ol> <li>Initialize the Voice Recognition System using the <a href="#osVoiceInit()">osVoiceInit()</a> function <p> </p>
</li><li>Initialize the registered word dictionary using the <a href="#osVoiceClearDictionary()">osVoiceClearDictionary()</a> function <p> </p>
</li><li>Register words to the registered word dictionary using the <a href="#osVoiceSetWord()">osVoiceSetWord()</a> function <p> </p>
</li><li>Start voice recognition using the <a href="#osVoiceStartReadData()"> osVoiceStartReadData()</a> function <p> </p>
</li><li>Acquire voice recognition results using the <a href="#osVoiceGetReadData()"> osVoiceGetReadData()</a> function. </li></ol>
<p> Detailed descriptions of these 5 processes are given in <a href="#07.1">Section 26.8.7.1., "Flow of Voice Recognition Processing."</a> Processing in which errors are returned as the return values for the various functions is explained in <a href="#07.2">Section 8.7.2., "Error Processing."</a> </p>
<p> <a name="07.1"></a> <b>Flow of Voice Recognition Processing</b> </p>
<ol> <li>Voice Recognition System Initialization Processing <br/> The <a href="#osVoiceInit()">osVoiceInit()</a> function is called in the processing here.  The osVoiceInit() function initializes the Voice Recognition System. <p> It is recommended that you first check what is connected to which port prior to initialization because standard controllers and the like other than the Voice Recognition System may be inserted into the controller ports as well.  This check can be accomplished with the osContStartQuery() function and the osContGetQuery() function. The Voice Recognition System is connected if the value of the member variable errno of the OSContStatus structure is 0 (zero), and if the AND (logical product) of the value for type and CONT_TYPE_MASK is CONT_TYPE_VOICE. </p>
<p> </p>
</li><li>Initialize Registered Word Dictionary <br/> The <a href="#osVoiceClearDictionary()">osVoiceClearDictionary()</a> function is called in the processing here.<p> The osVoiceClearDictionary() function initializes the registered word dictionary.  Initialize the dictionary before registering words using the <a href="#osVoiceSetWord()">osVoiceSetWord()</a> function. </p>
<p> </p>
</li><li>Register Words to Registered Word Dictionary <br/> The osVoiceSetWord() function is called in the processing here.  The osVoiceSetWord() function registers words which are to be registered in the registered word dictionary.  Since calling the osVoiceSetWord() function once registers one word, execute osVoiceSetWord() multiple times to register multiple words.  The number of words registered must match the number set by the <a href="#osVoiceClearDictionary()">osVoiceClearDictionary()</a> function.  Please note that an error (CONT_ERR_INVALID) will be generated when the <a href="#osVoiceStartReadData()">osVoiceStartReadData()</a> function is executed if the number of words registered is greater than or less than the specified number of words. <p> </p>
</li><li>Start Voice Recognition <br/> The <a href="#osVoiceStartReadData()">osVoiceStartReadData() </a>function is called in the processing here.  The osVoiceStartReadData() function is for starting voice recognition processing.  After osVoiceStartReadData() has been called, the recognition results can be acquired by calling osVoiceGetReadData().  In addition, call <a href="#osVoiceStopReadData()">osVoiceStopReadData()</a> to forcibly stop recognition after voice recognition has been started. <p> </p>
</li><li>Acquire Recognition Results <br/> The <a href="#osVoiceGetReadData()">osVoiceGetReadData()</a> function is called in the processing here.  The osVoiceGetReadData() function is for acquiring recognition results. <p> The recognition results are stored in the OSVoiceData structure.  Refer to the following example for the method of acquiring a recognized word from the data in the OSVoiceData structure.  Please refer to <a href="#06.8">Section 26.8.6.8, "Get Recognition Results,"</a> for details on the OSVoiceData structure. </p>
</li></ol>
<p> <b>Method for Acquiring a Recognized Word from the OSVoiceData Structure</b> </p>
<ol> <li>Registered words are stored in a character string matrix.  The word numbers of the registered words are 0, 1, 2, ... from the top of the matrix. <pre>u8 *registration_word[] = 	{&#10;"yakiniku",&#10;"mario",&#10;     .&#10;     .&#10;     .&#10;"pikachu"&#10;			};&#10;</pre>
<p> </p>
</li><li>Define OSVoiceData structure variable as follows. <pre>OSVoiceData		result;&#10;</pre>
<p> </p>
</li><li>The word group prepared in 1) is registered in the dictionary in order from the top of the matrix, and voice recognition is started.  The results are stored in result by acquiring the recognition results. <p> </p>
</li><li>The numbers of the registered words closest to the word which has been recognized are stored in the member variables answer[0]~[4] of result in order of the smallest distance value (in order of similarity).  When the word most similar to the recognized word has been acquired, it can be obtained in registration_word[result.answer[0]].  However, if result.answer_num is 0, there were no valid candidates.  In this case, processing is repeated from recognition result acquisition. <p> To continue recognition processing again after the voice has been detected again, repeat processing from (4). </p>
<p> In order to rapidly respond to voice input from the user, you may call the <a href="#osVoiceGetReadData()">osVoiceGetReadData()</a> function every frame to check for voice input from the user. </p>
</li></ol>
<p> <a name="07.2"></a> <b>Error Processing</b> <br/> Performing the processing shown below when an error is returned upon execution of the various functions. </p>
<p> If one of the five errors CONT_ERR_NO_CONTROLLER, CONT_ERR_DEVICE, CONT_ERR_CONTRFAIL, CONT_ERR_VOICE_NO_RESPONSE, or CONT_ERR_INVALID occurs when any of the various functions is executed, displayed a message and repeat processing from (1).  Since the two errors CONT_ERR_VOICE_NO_RESPONSE and CONT_ERR_INVALID are errors which are due to software or hardware failures or bugs, they will not normally occur. </p>
<p> If the CONT_ERR_VOICE_WORD error occurs when executing the <a href="#osVoiceSetWord()">osVoiceSetWord()</a> function, the word that was being registered at the time contains improper characters.  Re-register the proper word. </p>
<p> If the CONT_ERR_VOICE_MEMORY error occurs when executing the osVoiceSetWords() function, the dictionary has overflowed memory and no more words can be registered.  However, even if the number of registered words is less than the number which was set by the <a href="#osVoiceClearDictionary()">osVoiceClearDictionary()</a>function in this case, recognition processing can still be performed from (4) on. </p>
<p> Consequently, when this error occurs, store the number of words registered up to that point as the number of registered words and shift to the processing at (4).  To repeat registration, redo processing from (2). </p>
<p> If the CONT_ERR_NOT_READY error is returned during execution of the <a href="#osVoiceGetReadData()">osVoiceGetReadData()</a> function, either no voice has been input or recognition processing is still underway.  Wait a moment and retry the osVoiceGetReadData() function. </p>
<p> You may also refer to the sample program "voice" which uses Voice Recognition System functions.  It is stored under the /usr/src/PR/demos/ directory. </p>
<p> <a name="fig26-26"></a> <b>Figure 26.8.5</b>  Voice Recognition Processing Flow Chart </p>
<p> <table> <tbody><tr><td> <img alt="f26-08-05.gif" src="figures/f26-08-05.gif"/></td></tr>
</tbody></table>
</p>
<p> <a name="08"></a> <b>Precautions</b> <br/> </p>
<ol> <li>Recognition Accuracy <br/> The Voice Recognition System performs pattern characteristic extraction in syllable units to recognize one word.  Because of this, there are cases in which recognition accuracy may be slightly inferior to characteristic extraction in word units.  Since instances may arise in which the input voice cannot be recognized and the user is prompted to re-input, be particularly careful when real-time responses are required, as during an action game.  In these cases, take measures so as to avoid mis-recognition, such as keeping the number of registered words low, or registering only words whose pronunciations are completely different. <p> For example, keep the words which are registered in the dictionary at that time low, or mask those words registered in the dictionary which are not needed, so that the user selects from the restricted vocabulary.  Thus, the recognition success rate becomes very high since recognition is performed only from a limited small number of words. </p>
</li></ol>
<p> <a name="fig26-27"></a> <b>Figure 26.8.6</b>  Selection Branch </p>
<p> <table> <tbody><tr><td> <img alt="f26-08-06.gif" src="figures/f26-08-06.gif"/></td></tr>
</tbody></table>
</p>
<p> </p>
<ol> <li>To Change to a New Recognized Word During Recognition Processing <br/> To newly register a recognized word when the <a href="#osVoiceStartReadData()">osVoiceStartReadData()</a> function has been called and recognition processing is being executed, be sure to temporarily interrupt recognition processing with the <a href="#osVoiceStopReadData()">osVoiceStopReadData()</a> function.  Then repeat the <a href="#osVoiceClearDictionary()">osVoiceClearDictionary()</a> function. <p> </p>
</li><li>Registration to Recognized Word Dictionary <br/> Do not register words in the dictionary which contain invalid character combinations which would return an error when entered to the <a href="#osVoiceCheckWord()">osVoiceCheckWord()</a> function.  There are instances in which an error will not be returned and operation of the software will become unstable if the specific character combinations shown below are entered in the dictionary.</li></ol>
<p> <table> <tbody><tr><td> <img alt="t26-08-04.gif" src="figures/t26-08-04.gif"/></td></tr>
</tbody></table>
</p>
<p> </p>
<ol> <li>Precautions During Voice Input <br/> Depending on the words registered in the dictionary, valid word candidates may be output simply by coughing or breathing into the microphone.  Because of this, limit the acceptance of voice input to when a controller button is being pressed, or the like, so as to avoid erroneous recognition.  There may also be cases in which the Voice Recognition System is unable to complete preparation to accept voice input when voice input is performed at the same time that the button is pressed.  In this case, you may perform the following procedure. </li></ol>
<p> <a name="fig26-28"></a> <b>Figure 26.8.7</b>  Procedure for When Controller Button is Pressed </p>
<p> <table> <tbody><tr><td> <img alt="f26-08-07.gif" src="figures/f26-08-07.gif"/></td></tr>
</tbody></table>
</p>
<p> </p>
<ol> <li>Voice Input Gain Adjustment <br/> Since the voice detection threshold value is determined by the strength of the input signal at the time that recognition processing is started, there are instances when the voice level is high (when voice recognition is started) in which the threshold value becomes high, making it difficult to detect voice input.  If this occurs, try decreasing the gain to lower the voice level.  Do not change the gain during the game except when it can be assumed that there will be unexpectedly high voice input levels at the start of recognition. <p> </p>
</li><li>Precautions Regarding Warnings <br/> The warnings which are returned to the warning member variable of the OSVoiceData structure represent the reliability of the recognition results, but do not indicate a serious a failure as an error.  For instance, even if valid candidates are returned to the answer[] member variable, VOICE_WARN_NOT_FIT ("word is not among the recognized words") may be returned as a warning.  This will occur when the distance[0] member variable, which expresses the distance value of the No. 1 candidate word, is a value 1600 or greater, even though the answer_num member variable, which expresses the number of valid candidates, returns a value of 1 or more.  In this case, the judgment priority for the two member variables depends on the application, but the warning essentially can be ignored.  Use of the warning results is up to the discretion of the person creating the application. </li></ol>
<p> <table> <tbody><tr><td> Copyright © 1999<br/> Nintendo of America Inc. All Rights Reserved<br/> Nintendo and N64 are registered trademarks of Nintendo<br/> Last Updated January, 1999 </td></tr>
</tbody></table>
</p>
</div>
