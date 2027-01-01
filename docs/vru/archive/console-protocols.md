# Console Protocols · Voice Recognition Unit

[Archive](README.md) · [Original page](https://sites.google.com/site/consoleprotocols/home/nintendo-joy-bus-documentation/n64-specific/voice-recognition-unit)

<div><h1>Voice Recognition Unit</h1>
<p>Special Thanks: to Zoinkity, for sharing his research.</p>
<p>Note: I strongly recommend getting a more "professional" microphone. There are several options for under $20. The Samson R10S registered my words (adult male) about half the time. At this point I'm not sure if the problem is the VRU or the Microphone.</p>
<p>The Voice Recognition Unit may very well be the most complicated accessory available. It adds at least 5 new Joybus Commands some with sub-commands. Decoding all of these bits will take some time but I have some good data and I'm interested in feedback or others to challenge and disprove my assumptions. </p>
<p>At this time I'll point out, some documentation lists the Tx Length excluding the command byte. I specify the Tx value including the command byte because these are the values that are written to the PIF RAM.</p>
<p>At this time I have not identified the difference between the VRS and the VRU in it's responses, although the console can seem to tell.</p>
<p>Supported Commands</p>
<table> <tbody> <tr> <td> Command</td> <td> Description</td> <td> Console</td> <td>Required </td> <td>Parameters </td> <td> Tx Length</td> <td>Rx Length </td> </tr>
<tr> <td> 0xFF</td> <td> Reset / Info</td> <td> N64 / GC</td> <td>YES </td> <td>NO </td> <td>1 </td> <td>3 </td> </tr>
<tr> <td> 0x00</td> <td> Info</td> <td> N64 / GC </td> <td>YES </td> <td>NO </td> <td>1 </td> <td>3 </td> </tr>
<tr> <td> 0x01 </td> <td> Input Status </td> <td> N64 </td> <td> NO </td> <td> NO </td> <td> 1 </td> <td> 4 </td> </tr>
<tr> <td> 0x09</td> <td> Read from VRx</td> <td> N64</td> <td>VRU/VRS</td> <td>YES</td> <td>3</td> <td>25</td> </tr>
<tr> <td> 0x0A</td> <td> Write to VRx</td> <td> N64</td> <td>VRU/VRS</td> <td>YES </td> <td>17</td> <td>1</td> </tr>
<tr> <td> 0x0B</td> <td> Read Status VRx</td> <td> N64</td> <td>VRU/VRS</td> <td>YES </td> <td>3</td> <td>3</td> </tr>
<tr> <td> 0x0C</td> <td> Write Config VRx</td> <td> N64</td> <td>VRU/VRS</td> <td>YES</td> <td>7</td> <td>1</td> </tr>
<tr> <td> 0x0D</td> <td> Write Init VRx</td> <td> N64</td> <td>VRU/VRS</td> <td>YES</td> <td>3</td> <td>1</td> </tr>
</tbody> </table>
<h2>0xFF</h2>
<p>The 0xFF command is Joybus reset command. See 0x00 for more the rest of the details of the 0xFF response.</p>
<h2>0x00</h2>
<p>The VRU responds to the 0x00 command with 3 bytes either:</p>
<ul><li>0x00 0x01 0x00 </li><li>0x00 0x01 0x01</li></ul>
<p>    The last byte equal to 0x01 means that the VRU is fully initialized and can enable the microphone and attempt a word recognition. During initialization the status of this byte changes between 0x00 and 0x01, see the 0x0B for additional comments.</p>
<h2>0x01</h2>
<p>In my captured communication the 0x01 command was sent multiple times to the VRU. It was never responded to by the VRU.  I point this out as a situation where some developers expect the VRU to respond with an indication of an error, but it literally does not respond.</p>
<h2>0x09</h2>
<h2>0x0A</h2>
<p>At this time I have some theories about the 0x0A command being used to Load the word list to the VRU, but I cannot confirm this is true or the format of this data.</p>
<h2>0x0B</h2>
<p>This command is still theory but does appear several times in my captures, including as the last step of initialization and again immediately after some other commands. Up to this time there has been no parameter data only 0x00. My theory is the Dictionary mask command 0x00 means no word masking.</p>
<table> <tbody> <tr> <td> </td> <td> 1st byte</td> <td>2nd byte </td> <td>3rd byte </td> </tr>
<tr> <td> Console</td> <td>0x0B </td> <td>0x00 </td> <td>0x00 </td> </tr>
<tr> <td> VRU Response</td> <td> 0x00</td> <td> 0x00 </td> <td> 0x00 </td> </tr>
</tbody> </table>
<p>0x0C</p>
<p>I've found at least 2 'usages' of the 0x0C command there are 6 byte parameter positions and only 2 bytes with data identified so there are probably other unidentified usages.</p>
<table> <tbody> <tr> <td>Console</td> <td> 0x0C </td> <td> 0x00</td> <td> 0x00</td> <td> 0x00</td> <td> 0x00</td> <td> 0x01</td> <td> 0x00</td> </tr>
<tr> <td> VRU</td> <td> 0x97</td> <td> </td> <td> </td> <td> </td> <td> </td> <td> </td> <td> </td> </tr>
</tbody> </table>
<p>This 'zero' command occurs during initialization so may serve a different purpose than the following command which I'm much more clear on the usage. At this point I'm assuming that there is a 0x00 command that takes a 0x01 as a data parameter. </p>
<table> <tbody> <tr> <td> Console</td> <td> 0x0C</td> <td>0x00</td> <td>0x00 </td> <td>0x02 </td> <td> 0x00</td> <td>0x34 </td> <td> 0x00</td> </tr>
<tr> <td> VRU</td> <td> 0x35</td> <td> </td> <td> </td> <td> </td> <td> </td> <td> </td> <td> </td> </tr>
</tbody> </table>
<table> <tbody> <tr> <td> Console</td> <td>0x0D </td> <td> 0x98</td> <td>0x13</td> </tr>
<tr> <td> VRU</td> <td>0x00 </td> <td> </td> <td> </td> </tr>
</tbody> </table>
<table> <tbody> <tr> <td> Console</td> <td>0x0D </td> <td>0x02 </td> <td>0x19 </td> </tr>
<tr> <td> VRU</td> <td>0x00 </td> <td> </td> <td> </td> </tr>
</tbody> </table>
<table> <tbody> <tr> <td> 0x</td> <td>0 </td> <td>D </td> <td>9</td> <td>8 </td> <td>1 </td> <td>3</td> </tr>
<tr> <td> Console</td> <td> 0000</td> <td>1101 </td> <td>1001</td> <td>1000 </td> <td>0001 </td> <td>0011 </td> </tr>
</tbody> </table>
<table> <tbody> <tr> <td> <br/> </td> <td> Command</td> <td> Value (LSB)</td> <td> Sub Command</td> <td> CRC</td> </tr>
<tr> <td> Console</td> <td>0x0D </td> <td> XXX</td> <td> xxxxxxxx</td> <td> xxxxx</td> </tr>
</tbody> </table>
<p>This command is the primary command of the Clear Dictionary process. The value 0x34 tells the VRU to expect 52 words for the Voice Recognition Dictionary. The 0x02 is probably the sub-command to clear the dictionary.</p>
<h2>0x0D</h2>
<p>This is the command that I feel I've got the most real facts about, still some assumptions and unknowns. </p>
<p>First a couple of examples:</p>
<p>This gets a little more interesting when viewed as a bit pattern</p>
<p>After running this with multiple values it seemed to break down into specific pattern</p>
<p>For example:</p>
<table> <tbody> <tr> <td> </td> <td> Command</td> <td> Value (LSB)</td> <td> Sub Command</td> <td> CRC</td> </tr>
<tr> <td> Console</td> <td>0x0D </td> <td> 100 = 1</td> <td> 1100 0000</td> <td>10011 </td> </tr>
</tbody> </table>
<p>The sub commands identified so far are:</p>
<p>1100 0000 = Analog Gain Values 000 = 0 and 100 = 1</p>
<p>0001 0000 = Digital Gain, Values 000 = 0, 001 = 4, 111 = 7</p>
<p>Unidentified 0x0D sub commands</p>
<p>1111 0000 = ??, Value 000 = 0, occurs during init</p>
<p>0111 0000 = ??, Value 011 = 3, occurs during init</p>
<p>0100 0000 = ??, Value 000 = 0, occurs during init</p>
<p>1011 0000 = ??, Value 010 = 2, occurs during init</p>
<p>0001 1000 = ??, Value 000 = 0, occurs during init</p>
<p>0000 0000 = ??, Value 000 = 0, occurs after Push To Talk has been released. Maybe query how many matches</p>
<p><strong>Theory</strong></p>
<p>One of these 0x0D sub commands that occur during init may be able to modify the pitch used to detect voice, thereby letting an adult play the games.</p>
<p><strong>To confirm </strong>that the last 5 bits are a CRC, this would be identical to the CRC used for Controller PAK's even the same position in the Tx bytes, but even longer commands for the VRU don't seem to use a CRC check.</p>
<p>The following is the initialization sequence for the VRU, although there are other 0x00 and 0x01 commands that go across the wire, I don't believe they are part of this process. The Console sends the commands and the VRU responses are shown as nested steps.</p>
<ol><li>One ms (1/1000th of a second) LOW (Unsure if this is Console or VRU driven)<ol><li>US delay's 50 ms, JP delay 0.5 ms.</li></ol>
</li><li>0x0D 0x1E 0x0C<ol><li>0x00</li></ol>
</li><li>0x0D 0x6E 0x07<ol><li>0x00</li></ol>
</li><li>0x0D 0x08 0x0E<ol><li>0x00</li></ol>
</li><li>0x0D 0x56 0x18<ol><li>0x00</li></ol>
</li><li>0x0D 0x03 0x0F<ol><li>0x00</li></ol>
</li><li>0x0C 00 00 00 00 01 00<ol><li>0x97</li></ol>
</li><li>0x0B 0x00 0x00<ol><li>0x00 0x00 0x00</li></ol>
</li></ol>
<p><br/></p>
<p><br/></p>
<p>VRU Reference:</p>
<p><a href="ajLzRLze.txt">https://pastebin.com/ajLzRLze</a> by Zoinkity - USA VRU Sound Indicies (BEST source to Emulate)</p>
<p><a href="TcsfwpSM.txt">https://pastebin.com/TcsfwpSM</a> by Zoinkity - VRU Commands</p>
<p><a href="ajLzRLze.txt">https://pastebin.com/ajLzRLze</a> by Zoinkity Pronunciation of US VRU</p>
<p><a href="6UiErk5h.txt">https://pastebin.com/6UiErk5h</a> by Zoinkity - VRU Commands and Communication</p>
<p><a href="5Fr9G36N.txt">https://pastebin.com/5Fr9G36N</a> by Zoinkity VRU US Raw Capture</p>
<p><a href="rNe7CQNf.txt">https://pastebin.com/rNe7CQNf</a> by Zoinkity VRU - JP Raw Capture</p>
<p><a href="JWwSVUS7.txt">https://pastebin.com/JWwSVUS7</a> by Zoinkity - Hey You Pikachu Recognized Words</p>
<p><a href="kzMQBeTq.txt">https://pastebin.com/kzMQBeTq</a> by Zoinkity - Recognized words in Pikachu Genki de Chu</p>
<p><a href="z7qbnviN.txt">https://pastebin.com/z7qbnviN</a> by Zoinkkity - Densha de Go 64 VRU recognized words</p>
<p>Zoinkity - pastebin site : <a href="https://pastebin.com/u/Zoinkity">https://pastebin.com/u/Zoinkity</a></p>
<p>VRS Reference: <a href="https://tcrf.net/Densha_de_GO!_64/en#VRS_Test">https://tcrf.net/Densha_de_GO!_64/en#VRS_Test</a> </p>
<p>VRU Emulation Forum post: <a href="http://www.emutalk.net/threads/55279-Hey-You!-Pikachu-Possible-HLE-Implementation">http://www.emutalk.net/threads/55279-Hey-You!-Pikachu-Possible-HLE-Implementation</a></p>
</div>
