<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE eagle SYSTEM "eagle.dtd">
<eagle version="9.6.2">
<drawing>
<settings>
<setting alwaysvectorfont="no"/>
<setting verticaltext="up"/>
</settings>
<grid distance="2.54" unitdist="mm" unit="mm" style="lines" multiple="1" display="no" altdistance="0.05" altunitdist="mm" altunit="mm"/>
<layers>
<layer number="1" name="Top" color="4" fill="1" visible="no" active="yes"/>
<layer number="2" name="Route2" color="1" fill="3" visible="no" active="yes"/>
<layer number="15" name="Route15" color="4" fill="6" visible="no" active="yes"/>
<layer number="16" name="Bottom" color="1" fill="1" visible="no" active="yes"/>
<layer number="17" name="Pads" color="2" fill="1" visible="no" active="yes"/>
<layer number="18" name="Vias" color="14" fill="1" visible="no" active="yes"/>
<layer number="19" name="Unrouted" color="6" fill="1" visible="no" active="yes"/>
<layer number="20" name="Dimension" color="24" fill="1" visible="no" active="yes"/>
<layer number="21" name="tPlace" color="7" fill="1" visible="no" active="yes"/>
<layer number="22" name="bPlace" color="7" fill="1" visible="no" active="yes"/>
<layer number="23" name="tOrigins" color="15" fill="1" visible="no" active="yes"/>
<layer number="24" name="bOrigins" color="15" fill="1" visible="no" active="yes"/>
<layer number="25" name="tNames" color="7" fill="1" visible="no" active="yes"/>
<layer number="26" name="bNames" color="7" fill="1" visible="no" active="yes"/>
<layer number="27" name="tValues" color="7" fill="1" visible="no" active="yes"/>
<layer number="28" name="bValues" color="7" fill="1" visible="no" active="yes"/>
<layer number="29" name="tStop" color="2" fill="3" visible="no" active="yes"/>
<layer number="30" name="bStop" color="5" fill="6" visible="no" active="yes"/>
<layer number="31" name="tCream" color="7" fill="4" visible="no" active="yes"/>
<layer number="32" name="bCream" color="7" fill="5" visible="no" active="yes"/>
<layer number="33" name="tFinish" color="6" fill="3" visible="no" active="yes"/>
<layer number="34" name="bFinish" color="6" fill="6" visible="no" active="yes"/>
<layer number="35" name="tGlue" color="7" fill="4" visible="no" active="yes"/>
<layer number="36" name="bGlue" color="7" fill="5" visible="no" active="yes"/>
<layer number="37" name="tTest" color="7" fill="1" visible="no" active="yes"/>
<layer number="38" name="bTest" color="7" fill="1" visible="no" active="yes"/>
<layer number="39" name="tKeepout" color="4" fill="11" visible="no" active="yes"/>
<layer number="40" name="bKeepout" color="1" fill="11" visible="no" active="yes"/>
<layer number="41" name="tRestrict" color="4" fill="10" visible="no" active="yes"/>
<layer number="42" name="bRestrict" color="1" fill="10" visible="no" active="yes"/>
<layer number="43" name="vRestrict" color="2" fill="10" visible="no" active="yes"/>
<layer number="44" name="Drills" color="7" fill="1" visible="no" active="yes"/>
<layer number="45" name="Holes" color="7" fill="1" visible="no" active="yes"/>
<layer number="46" name="Milling" color="3" fill="1" visible="no" active="yes"/>
<layer number="47" name="Measures" color="7" fill="1" visible="no" active="yes"/>
<layer number="48" name="Document" color="7" fill="1" visible="no" active="yes"/>
<layer number="49" name="Reference" color="7" fill="1" visible="no" active="yes"/>
<layer number="51" name="tDocu" color="7" fill="1" visible="no" active="yes"/>
<layer number="52" name="bDocu" color="7" fill="1" visible="no" active="yes"/>
<layer number="91" name="Nets" color="2" fill="1" visible="yes" active="yes"/>
<layer number="92" name="Busses" color="1" fill="1" visible="yes" active="yes"/>
<layer number="93" name="Pins" color="2" fill="1" visible="yes" active="yes"/>
<layer number="94" name="Symbols" color="4" fill="1" visible="yes" active="yes"/>
<layer number="95" name="Names" color="7" fill="1" visible="yes" active="yes"/>
<layer number="96" name="Values" color="7" fill="1" visible="yes" active="yes"/>
<layer number="97" name="Info" color="7" fill="1" visible="yes" active="yes"/>
<layer number="98" name="Guide" color="6" fill="1" visible="yes" active="yes"/>
</layers>

<schematic xreflabel="%F%N/%S.%C%R" xrefpart="/%S.%C%R">
<libraries>
<library name="monban_oyadori">
<packages>
<package name="ESP32-S3-WROOM-1">
<description>Espressif ESP32-S3-WROOM-1 land pattern (KiCad RF_Module).</description><rectangle x1="-3.35" y1="-1.51" x2="-2.45" y2="-0.61" layer="31"/>
<rectangle x1="-3.35" y1="-2.91" x2="-2.45" y2="-2.01" layer="31"/>
<rectangle x1="-3.35" y1="-4.31" x2="-2.45" y2="-3.41" layer="31"/>
<rectangle x1="-1.95" y1="-1.51" x2="-1.05" y2="-0.61" layer="31"/>
<rectangle x1="-1.95" y1="-2.91" x2="-1.05" y2="-2.01" layer="31"/>
<rectangle x1="-1.95" y1="-4.31" x2="-1.05" y2="-3.41" layer="31"/>
<rectangle x1="-0.55" y1="-1.51" x2="0.35" y2="-0.61" layer="31"/>
<rectangle x1="-0.55" y1="-2.91" x2="0.35" y2="-2.01" layer="31"/>
<rectangle x1="-0.55" y1="-4.31" x2="0.35" y2="-3.41" layer="31"/>
<smd name="1" x="-8.75" y="5.26" dx="1.5" dy="0.9" layer="1"/>
<smd name="2" x="-8.75" y="3.99" dx="1.5" dy="0.9" layer="1"/>
<smd name="3" x="-8.75" y="2.72" dx="1.5" dy="0.9" layer="1"/>
<smd name="4" x="-8.75" y="1.45" dx="1.5" dy="0.9" layer="1"/>
<smd name="5" x="-8.75" y="0.18" dx="1.5" dy="0.9" layer="1"/>
<smd name="6" x="-8.75" y="-1.09" dx="1.5" dy="0.9" layer="1"/>
<smd name="7" x="-8.75" y="-2.36" dx="1.5" dy="0.9" layer="1"/>
<smd name="8" x="-8.75" y="-3.63" dx="1.5" dy="0.9" layer="1"/>
<smd name="9" x="-8.75" y="-4.9" dx="1.5" dy="0.9" layer="1"/>
<smd name="10" x="-8.75" y="-6.17" dx="1.5" dy="0.9" layer="1"/>
<smd name="11" x="-8.75" y="-7.44" dx="1.5" dy="0.9" layer="1"/>
<smd name="12" x="-8.75" y="-8.71" dx="1.5" dy="0.9" layer="1"/>
<smd name="13" x="-8.75" y="-9.98" dx="1.5" dy="0.9" layer="1"/>
<smd name="14" x="-8.75" y="-11.25" dx="1.5" dy="0.9" layer="1"/>
<smd name="15" x="-6.985" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="16" x="-5.715" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="17" x="-4.445" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="18" x="-3.175" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="19" x="-1.905" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="20" x="-0.635" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="21" x="0.635" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="22" x="1.905" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="23" x="3.175" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="24" x="4.445" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="25" x="5.715" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="26" x="6.985" y="-12.5" dx="0.9" dy="1.5" layer="1"/>
<smd name="27" x="8.75" y="-11.25" dx="1.5" dy="0.9" layer="1"/>
<smd name="28" x="8.75" y="-9.98" dx="1.5" dy="0.9" layer="1"/>
<smd name="29" x="8.75" y="-8.71" dx="1.5" dy="0.9" layer="1"/>
<smd name="30" x="8.75" y="-7.44" dx="1.5" dy="0.9" layer="1"/>
<smd name="31" x="8.75" y="-6.17" dx="1.5" dy="0.9" layer="1"/>
<smd name="32" x="8.75" y="-4.9" dx="1.5" dy="0.9" layer="1"/>
<smd name="33" x="8.75" y="-3.63" dx="1.5" dy="0.9" layer="1"/>
<smd name="34" x="8.75" y="-2.36" dx="1.5" dy="0.9" layer="1"/>
<smd name="35" x="8.75" y="-1.09" dx="1.5" dy="0.9" layer="1"/>
<smd name="36" x="8.75" y="0.18" dx="1.5" dy="0.9" layer="1"/>
<smd name="37" x="8.75" y="1.45" dx="1.5" dy="0.9" layer="1"/>
<smd name="38" x="8.75" y="2.72" dx="1.5" dy="0.9" layer="1"/>
<smd name="39" x="8.75" y="3.99" dx="1.5" dy="0.9" layer="1"/>
<smd name="40" x="8.75" y="5.26" dx="1.5" dy="0.9" layer="1"/>
<pad name="41" x="-2.9" y="-1.76" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@2" x="-2.9" y="-3.16" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@3" x="-2.2" y="-1.06" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@4" x="-2.2" y="-2.46" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@5" x="-2.2" y="-3.86" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@6" x="-1.5" y="-1.76" drill="0.2" diameter="0.6" shape="round"/>
<smd name="41@7" x="-1.5" y="-2.46" dx="3.9" dy="3.9" layer="1" cream="no"/>
<pad name="41@8" x="-1.5" y="-3.16" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@9" x="-0.8" y="-1.06" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@10" x="-0.8" y="-2.46" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@11" x="-0.8" y="-3.86" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@12" x="-0.1" y="-1.76" drill="0.2" diameter="0.6" shape="round"/>
<pad name="41@13" x="-0.1" y="-3.16" drill="0.2" diameter="0.6" shape="round"/>
<wire x1="-9.2" y1="12.9" x2="-9.2" y2="6.7" width="0.12" layer="21"/>
<wire x1="-9.2" y1="12.9" x2="9.2" y2="12.9" width="0.12" layer="21"/>
<wire x1="-9.2" y1="-11.95" x2="-9.2" y2="-12.95" width="0.12" layer="21"/>
<wire x1="-9.2" y1="-12.95" x2="-7.7" y2="-12.95" width="0.12" layer="21"/>
<wire x1="9.2" y1="12.9" x2="9.2" y2="6.7" width="0.12" layer="21"/>
<wire x1="9.2" y1="-12.95" x2="7.7" y2="-12.95" width="0.12" layer="21"/>
<wire x1="9.2" y1="-12.95" x2="9.2" y2="-11.95" width="0.12" layer="21"/>
<wire x1="-9" y1="12.75" x2="9" y2="12.75" width="0.1" layer="51"/>
<wire x1="-9" y1="6.75" x2="9" y2="6.75" width="0.1" layer="51"/>
<wire x1="-9" y1="-12.75" x2="-9" y2="12.75" width="0.1" layer="51"/>
<wire x1="-9" y1="-12.75" x2="9" y2="-12.75" width="0.1" layer="51"/>
<wire x1="9" y1="-12.75" x2="9" y2="12.75" width="0.1" layer="51"/>
<text x="-24" y="27.95" size="0.5" layer="25">&gt;NAME</text>
<text x="-24" y="-14.15" size="0.5" layer="27">&gt;VALUE</text>
<text x="-1.5" y="9.5" size="1" layer="51">ANT</text>
</package>
<package name="USB-C_GCT_USB4110">
<description>GCT USB4110 USB 2.0 Type-C receptacle, SMT top mount.</description><hole x="-2.89" y="2.605" drill="0.65"/>
<hole x="2.89" y="2.605" drill="0.65"/>
<smd name="A1" x="-3.2" y="3.68" dx="0.6" dy="1.15" layer="1" roundness="50"/>
<smd name="A4" x="-2.4" y="3.68" dx="0.6" dy="1.15" layer="1" roundness="50"/>
<smd name="A5" x="-1.25" y="3.68" dx="0.3" dy="1.15" layer="1" roundness="50"/>
<smd name="A6" x="-0.25" y="3.68" dx="0.3" dy="1.15" layer="1" roundness="50"/>
<smd name="A7" x="0.25" y="3.68" dx="0.3" dy="1.15" layer="1" roundness="50"/>
<smd name="A8" x="1.25" y="3.68" dx="0.3" dy="1.15" layer="1" roundness="50"/>
<smd name="A9" x="2.4" y="3.68" dx="0.6" dy="1.15" layer="1" roundness="50"/>
<smd name="A12" x="3.2" y="3.68" dx="0.6" dy="1.15" layer="1" roundness="50"/>
<smd name="B1" x="3.2" y="3.68" dx="0.6" dy="1.15" layer="1" roundness="50"/>
<smd name="B4" x="2.4" y="3.68" dx="0.6" dy="1.15" layer="1" roundness="50"/>
<smd name="B5" x="1.75" y="3.68" dx="0.3" dy="1.15" layer="1" roundness="50"/>
<smd name="B6" x="0.75" y="3.68" dx="0.3" dy="1.15" layer="1" roundness="50"/>
<smd name="B7" x="-0.75" y="3.68" dx="0.3" dy="1.15" layer="1" roundness="50"/>
<smd name="B8" x="-1.75" y="3.68" dx="0.3" dy="1.15" layer="1" roundness="50"/>
<smd name="B9" x="-2.4" y="3.68" dx="0.6" dy="1.15" layer="1" roundness="50"/>
<smd name="B12" x="-3.2" y="3.68" dx="0.6" dy="1.15" layer="1" roundness="50"/>
<smd name="SH" x="-5.11" y="3.105" dx="2.18" dy="2" layer="1" roundness="25"/>
<smd name="SH@2" x="-5.11" y="-0.825" dx="2.18" dy="2" layer="1" roundness="25"/>
<smd name="SH@3" x="5.11" y="3.105" dx="2.18" dy="2" layer="1" roundness="25"/>
<smd name="SH@4" x="5.11" y="-0.825" dx="2.18" dy="2" layer="1" roundness="25"/>
<wire x1="-4.58" y1="0.435" x2="-4.58" y2="1.845" width="0.12" layer="21"/>
<wire x1="-3.76" y1="4.515" x2="-3.76" y2="4.365" width="0.12" layer="21"/>
<wire x1="-2.96" y1="4.515" x2="-3.76" y2="4.515" width="0.12" layer="21"/>
<wire x1="4.58" y1="0.435" x2="4.58" y2="1.845" width="0.12" layer="21"/>
<wire x1="-3.7" y1="3.675" x2="-3.2" y2="3.095" width="0.1" layer="51"/>
<wire x1="-3.2" y1="3.095" x2="-2.7" y2="3.675" width="0.1" layer="51"/>
<wire x1="-4.47" y1="3.675" x2="4.47" y2="3.675" width="0.1" layer="51"/>
<wire x1="4.47" y1="3.675" x2="4.47" y2="-3.675" width="0.1" layer="51"/>
<wire x1="4.47" y1="-3.675" x2="-4.47" y2="-3.675" width="0.1" layer="51"/>
<wire x1="-4.47" y1="-3.675" x2="-4.47" y2="3.675" width="0.1" layer="51"/>
<text x="-6.7" y="4.96" size="0.5" layer="25">&gt;NAME</text>
<text x="-6.7" y="-4.88" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="SOT-23-5">
<smd name="1" x="-1.1375" y="0.95" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<smd name="2" x="-1.1375" y="0" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<smd name="3" x="-1.1375" y="-0.95" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<smd name="4" x="1.1375" y="-0.95" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<smd name="5" x="1.1375" y="0.95" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<wire x1="-0.91" y1="1.56" x2="0.91" y2="1.56" width="0.12" layer="21"/>
<wire x1="-0.91" y1="1.51" x2="-0.91" y2="1.56" width="0.12" layer="21"/>
<wire x1="-0.91" y1="-1.56" x2="-0.91" y2="-1.51" width="0.12" layer="21"/>
<wire x1="0.91" y1="1.56" x2="0.91" y2="1.51" width="0.12" layer="21"/>
<wire x1="0.91" y1="0.39" x2="0.91" y2="-0.39" width="0.12" layer="21"/>
<wire x1="0.91" y1="-1.51" x2="0.91" y2="-1.56" width="0.12" layer="21"/>
<wire x1="0.91" y1="-1.56" x2="-0.91" y2="-1.56" width="0.12" layer="21"/>
<text x="-2.05" y="1.9" size="0.5" layer="25">&gt;NAME</text>
<text x="-2.05" y="-2.4" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="TQFN-16_3X3_EP1.23">
<rectangle x1="-0.56" y1="0.06" x2="-0.06" y2="0.56" layer="31"/>
<rectangle x1="-0.56" y1="-0.56" x2="-0.06" y2="-0.06" layer="31"/>
<rectangle x1="0.06" y1="0.06" x2="0.56" y2="0.56" layer="31"/>
<rectangle x1="0.06" y1="-0.56" x2="0.56" y2="-0.06" layer="31"/>
<smd name="1" x="-1.4375" y="0.75" dx="0.825" dy="0.25" layer="1" roundness="50"/>
<smd name="2" x="-1.4375" y="0.25" dx="0.825" dy="0.25" layer="1" roundness="50"/>
<smd name="3" x="-1.4375" y="-0.25" dx="0.825" dy="0.25" layer="1" roundness="50"/>
<smd name="4" x="-1.4375" y="-0.75" dx="0.825" dy="0.25" layer="1" roundness="50"/>
<smd name="5" x="-0.75" y="-1.4375" dx="0.25" dy="0.825" layer="1" roundness="50"/>
<smd name="6" x="-0.25" y="-1.4375" dx="0.25" dy="0.825" layer="1" roundness="50"/>
<smd name="7" x="0.25" y="-1.4375" dx="0.25" dy="0.825" layer="1" roundness="50"/>
<smd name="8" x="0.75" y="-1.4375" dx="0.25" dy="0.825" layer="1" roundness="50"/>
<smd name="9" x="1.4375" y="-0.75" dx="0.825" dy="0.25" layer="1" roundness="50"/>
<smd name="10" x="1.4375" y="-0.25" dx="0.825" dy="0.25" layer="1" roundness="50"/>
<smd name="11" x="1.4375" y="0.25" dx="0.825" dy="0.25" layer="1" roundness="50"/>
<smd name="12" x="1.4375" y="0.75" dx="0.825" dy="0.25" layer="1" roundness="50"/>
<smd name="13" x="0.75" y="1.4375" dx="0.25" dy="0.825" layer="1" roundness="50"/>
<smd name="14" x="0.25" y="1.4375" dx="0.25" dy="0.825" layer="1" roundness="50"/>
<smd name="15" x="-0.25" y="1.4375" dx="0.25" dy="0.825" layer="1" roundness="50"/>
<smd name="16" x="-0.75" y="1.4375" dx="0.25" dy="0.825" layer="1" roundness="50"/>
<smd name="17" x="0" y="0" dx="1.23" dy="1.23" layer="1" cream="no"/>
<wire x1="-1.61" y1="1.135" x2="-1.61" y2="1.37" width="0.12" layer="21"/>
<wire x1="-1.61" y1="-1.61" x2="-1.61" y2="-1.135" width="0.12" layer="21"/>
<wire x1="-1.3132" y1="1.61" x2="-1.135" y2="1.61" width="0.12" layer="21"/>
<wire x1="-1.135" y1="-1.61" x2="-1.61" y2="-1.61" width="0.12" layer="21"/>
<wire x1="1.135" y1="1.61" x2="1.61" y2="1.61" width="0.12" layer="21"/>
<wire x1="1.61" y1="1.61" x2="1.61" y2="1.135" width="0.12" layer="21"/>
<wire x1="1.61" y1="-1.135" x2="1.61" y2="-1.61" width="0.12" layer="21"/>
<wire x1="1.61" y1="-1.61" x2="1.135" y2="-1.61" width="0.12" layer="21"/>
<text x="-2.1" y="2.3" size="0.5" layer="25">&gt;NAME</text>
<text x="-2.1" y="-2.8" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="LMD3526T">
<description>LinkMems LMD3526T261 top-port PDM microphone, 3.50 x 2.65 mm. Land pattern per datasheet.</description><smd name="1" x="0.885" y="1.105" dx="0.62" dy="1.03" layer="1"/>
<smd name="2" x="0" y="1.105" dx="0.5" dy="1.03" layer="1"/>
<smd name="3" x="-0.885" y="1.105" dx="0.62" dy="1.03" layer="1"/>
<smd name="4" x="-0.885" y="-1.105" dx="0.62" dy="1.03" layer="1"/>
<smd name="5" x="0" y="-1.105" dx="0.5" dy="1.03" layer="1"/>
<smd name="6" x="0.885" y="-1.105" dx="0.62" dy="1.03" layer="1"/>
<wire x1="-1.325" y1="-1.75" x2="1.325" y2="-1.75" width="0.08" layer="51"/>
<wire x1="1.325" y1="-1.75" x2="1.325" y2="1.75" width="0.08" layer="51"/>
<wire x1="1.325" y1="1.75" x2="-1.325" y2="1.75" width="0.08" layer="51"/>
<wire x1="-1.325" y1="1.75" x2="-1.325" y2="-1.75" width="0.08" layer="51"/>
<circle x="0" y="0.87" radius="0.25" width="0.05" layer="51"/>
<wire x1="1.45" y1="1.85" x2="1.45" y2="1.35" width="0.1" layer="21"/>
<wire x1="1.45" y1="1.85" x2="0.95" y2="1.85" width="0.1" layer="21"/>
<text x="-1.3" y="2" size="0.5" layer="25">&gt;NAME</text>
<text x="-1.3" y="-2.5" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="SW_B3U-1000P">
<smd name="1" x="-1.7" y="0" dx="0.9" dy="1.7" layer="1"/>
<smd name="2" x="1.7" y="0" dx="0.9" dy="1.7" layer="1"/>
<wire x1="-1.65" y1="1.4" x2="1.65" y2="1.4" width="0.12" layer="21"/>
<wire x1="-1.65" y1="1.1" x2="-1.65" y2="1.4" width="0.12" layer="21"/>
<wire x1="-1.65" y1="-1.1" x2="-1.65" y2="-1.4" width="0.12" layer="21"/>
<wire x1="-1.65" y1="-1.4" x2="1.65" y2="-1.4" width="0.12" layer="21"/>
<wire x1="1.65" y1="1.4" x2="1.65" y2="1.1" width="0.12" layer="21"/>
<wire x1="1.65" y1="-1.4" x2="1.65" y2="-1.1" width="0.12" layer="21"/>
<wire x1="-1.5" y1="1.25" x2="1.5" y2="1.25" width="0.1" layer="51"/>
<wire x1="-1.5" y1="-1.25" x2="-1.5" y2="1.25" width="0.1" layer="51"/>
<wire x1="1.5" y1="1.25" x2="1.5" y2="-1.25" width="0.1" layer="51"/>
<wire x1="1.5" y1="-1.25" x2="-1.5" y2="-1.25" width="0.1" layer="51"/>
<circle x="0" y="0" radius="0.75" width="0.12" layer="51"/>
<text x="-2.4" y="1.85" size="0.5" layer="25">&gt;NAME</text>
<text x="-2.4" y="-2.35" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="SOT-23-6">
<smd name="1" x="-1.1375" y="0.95" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<smd name="2" x="-1.1375" y="0" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<smd name="3" x="-1.1375" y="-0.95" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<smd name="4" x="1.1375" y="-0.95" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<smd name="5" x="1.1375" y="0" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<smd name="6" x="1.1375" y="0.95" dx="1.325" dy="0.6" layer="1" roundness="50"/>
<wire x1="-0.91" y1="1.56" x2="0.91" y2="1.56" width="0.12" layer="21"/>
<wire x1="-0.91" y1="1.51" x2="-0.91" y2="1.56" width="0.12" layer="21"/>
<wire x1="-0.91" y1="-1.56" x2="-0.91" y2="-1.51" width="0.12" layer="21"/>
<wire x1="0.91" y1="1.56" x2="0.91" y2="1.51" width="0.12" layer="21"/>
<wire x1="0.91" y1="-1.51" x2="0.91" y2="-1.56" width="0.12" layer="21"/>
<wire x1="0.91" y1="-1.56" x2="-0.91" y2="-1.56" width="0.12" layer="21"/>
<text x="-2.05" y="1.9" size="0.5" layer="25">&gt;NAME</text>
<text x="-2.05" y="-2.4" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="AVX9296-200_2P">
<description>Kyocera AVX 9296-200 2-pole push-in wire terminal (horizontal SMT). Wire enters at -y.</description><smd name="1" x="-1.5" y="-1.95" dx="1.6" dy="2.3" layer="1"/>
<smd name="1@2" x="-1.5" y="1.45" dx="1.6" dy="2.3" layer="1"/>
<smd name="2" x="1.5" y="-1.95" dx="1.6" dy="2.3" layer="1"/>
<smd name="2@2" x="1.5" y="1.45" dx="1.6" dy="2.3" layer="1"/>
<wire x1="-3" y1="-3.5" x2="3" y2="-3.5" width="0.08" layer="51"/>
<wire x1="3" y1="-3.5" x2="3" y2="3.5" width="0.08" layer="51"/>
<wire x1="3" y1="3.5" x2="-3" y2="3.5" width="0.08" layer="51"/>
<wire x1="-3" y1="3.5" x2="-3" y2="-3.5" width="0.08" layer="51"/>
<wire x1="-3.1" y1="-3.6" x2="3.1" y2="-3.6" width="0.12" layer="21"/>
<text x="-3" y="3.7" size="0.5" layer="25">&gt;NAME</text>
</package>
<package name="R_0402">
<smd name="1" x="-0.51" y="0" dx="0.54" dy="0.64" layer="1" roundness="50"/>
<smd name="2" x="0.51" y="0" dx="0.54" dy="0.64" layer="1" roundness="50"/>
<wire x1="-0.1536" y1="0.38" x2="0.1536" y2="0.38" width="0.12" layer="21"/>
<wire x1="-0.1536" y1="-0.38" x2="0.1536" y2="-0.38" width="0.12" layer="21"/>
<wire x1="-0.525" y1="0.27" x2="0.525" y2="0.27" width="0.1" layer="51"/>
<wire x1="0.525" y1="0.27" x2="0.525" y2="-0.27" width="0.1" layer="51"/>
<wire x1="0.525" y1="-0.27" x2="-0.525" y2="-0.27" width="0.1" layer="51"/>
<wire x1="-0.525" y1="-0.27" x2="-0.525" y2="0.27" width="0.1" layer="51"/>
<text x="-0.93" y="0.67" size="0.5" layer="25">&gt;NAME</text>
<text x="-0.93" y="-1.17" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="C_0805">
<smd name="1" x="-0.95" y="0" dx="1" dy="1.45" layer="1" roundness="50"/>
<smd name="2" x="0.95" y="0" dx="1" dy="1.45" layer="1" roundness="50"/>
<wire x1="-0.2613" y1="0.735" x2="0.2613" y2="0.735" width="0.12" layer="21"/>
<wire x1="-0.2613" y1="-0.735" x2="0.2613" y2="-0.735" width="0.12" layer="21"/>
<wire x1="-1" y1="0.625" x2="1" y2="0.625" width="0.1" layer="51"/>
<wire x1="1" y1="0.625" x2="1" y2="-0.625" width="0.1" layer="51"/>
<wire x1="1" y1="-0.625" x2="-1" y2="-0.625" width="0.1" layer="51"/>
<wire x1="-1" y1="-0.625" x2="-1" y2="0.625" width="0.1" layer="51"/>
<text x="-1.7" y="1.18" size="0.5" layer="25">&gt;NAME</text>
<text x="-1.7" y="-1.68" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="C_0402">
<smd name="1" x="-0.48" y="0" dx="0.56" dy="0.62" layer="1" roundness="50"/>
<smd name="2" x="0.48" y="0" dx="0.56" dy="0.62" layer="1" roundness="50"/>
<wire x1="-0.1078" y1="0.36" x2="0.1078" y2="0.36" width="0.12" layer="21"/>
<wire x1="-0.1078" y1="-0.36" x2="0.1078" y2="-0.36" width="0.12" layer="21"/>
<wire x1="-0.5" y1="0.25" x2="0.5" y2="0.25" width="0.1" layer="51"/>
<wire x1="0.5" y1="0.25" x2="0.5" y2="-0.25" width="0.1" layer="51"/>
<wire x1="0.5" y1="-0.25" x2="-0.5" y2="-0.25" width="0.1" layer="51"/>
<wire x1="-0.5" y1="-0.25" x2="-0.5" y2="0.25" width="0.1" layer="51"/>
<text x="-0.91" y="0.66" size="0.5" layer="25">&gt;NAME</text>
<text x="-0.91" y="-1.16" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="C_0603">
<smd name="1" x="-0.775" y="0" dx="0.9" dy="0.95" layer="1" roundness="50"/>
<smd name="2" x="0.775" y="0" dx="0.9" dy="0.95" layer="1" roundness="50"/>
<wire x1="-0.1406" y1="0.51" x2="0.1406" y2="0.51" width="0.12" layer="21"/>
<wire x1="-0.1406" y1="-0.51" x2="0.1406" y2="-0.51" width="0.12" layer="21"/>
<wire x1="-0.8" y1="0.4" x2="0.8" y2="0.4" width="0.1" layer="51"/>
<wire x1="0.8" y1="0.4" x2="0.8" y2="-0.4" width="0.1" layer="51"/>
<wire x1="0.8" y1="-0.4" x2="-0.8" y2="-0.4" width="0.1" layer="51"/>
<wire x1="-0.8" y1="-0.4" x2="-0.8" y2="0.4" width="0.1" layer="51"/>
<text x="-1.48" y="0.93" size="0.5" layer="25">&gt;NAME</text>
<text x="-1.48" y="-1.43" size="0.5" layer="27">&gt;VALUE</text>
</package>
<package name="C_1206">
<smd name="1" x="-1.475" y="0" dx="1.05" dy="1.75" layer="1" roundness="50"/>
<smd name="2" x="1.475" y="0" dx="1.05" dy="1.75" layer="1" roundness="50"/>
<wire x1="-0.7113" y1="0.91" x2="0.7113" y2="0.91" width="0.12" layer="21"/>
<wire x1="-0.7113" y1="-0.91" x2="0.7113" y2="-0.91" width="0.12" layer="21"/>
<wire x1="-1.6" y1="0.8" x2="1.6" y2="0.8" width="0.1" layer="51"/>
<wire x1="1.6" y1="0.8" x2="1.6" y2="-0.8" width="0.1" layer="51"/>
<wire x1="1.6" y1="-0.8" x2="-1.6" y2="-0.8" width="0.1" layer="51"/>
<wire x1="-1.6" y1="-0.8" x2="-1.6" y2="0.8" width="0.1" layer="51"/>
<text x="-2.28" y="1.32" size="0.5" layer="25">&gt;NAME</text>
<text x="-2.28" y="-1.82" size="0.5" layer="27">&gt;VALUE</text>
</package>
</packages>
<symbols>
<symbol name="ESP32-S3-WROOM-1">
<wire x1="-12.7" y1="-29.21" x2="12.7" y2="-29.21" width="0.254" layer="94"/>
<wire x1="12.7" y1="-29.21" x2="12.7" y2="29.21" width="0.254" layer="94"/>
<wire x1="12.7" y1="29.21" x2="-12.7" y2="29.21" width="0.254" layer="94"/>
<wire x1="-12.7" y1="29.21" x2="-12.7" y2="-29.21" width="0.254" layer="94"/>
<text x="-12.7" y="30.48" size="1.778" layer="95">&gt;NAME</text>
<text x="-12.7" y="-32.21" size="1.778" layer="96">&gt;VALUE</text>
<text x="0" y="0" size="1.27" layer="97" align="center">ESP32-S3-WROOM-1</text>
<pin name="3V3" x="-17.78" y="26.67" length="middle" direction="pas"/>
<pin name="EN" x="-17.78" y="24.13" length="middle" direction="pas"/>
<pin name="IO0" x="-17.78" y="21.59" length="middle" direction="pas"/>
<pin name="IO1" x="-17.78" y="19.05" length="middle" direction="pas"/>
<pin name="IO2" x="-17.78" y="16.51" length="middle" direction="pas"/>
<pin name="IO3" x="-17.78" y="13.97" length="middle" direction="pas"/>
<pin name="IO4" x="-17.78" y="11.43" length="middle" direction="pas"/>
<pin name="IO5" x="-17.78" y="8.89" length="middle" direction="pas"/>
<pin name="IO6" x="-17.78" y="6.35" length="middle" direction="pas"/>
<pin name="IO7" x="-17.78" y="3.81" length="middle" direction="pas"/>
<pin name="IO8" x="-17.78" y="1.27" length="middle" direction="pas"/>
<pin name="IO9" x="-17.78" y="-1.27" length="middle" direction="pas"/>
<pin name="IO10" x="-17.78" y="-3.81" length="middle" direction="pas"/>
<pin name="IO11" x="-17.78" y="-6.35" length="middle" direction="pas"/>
<pin name="IO12" x="-17.78" y="-8.89" length="middle" direction="pas"/>
<pin name="IO13" x="-17.78" y="-11.43" length="middle" direction="pas"/>
<pin name="IO14" x="-17.78" y="-13.97" length="middle" direction="pas"/>
<pin name="IO15" x="-17.78" y="-16.51" length="middle" direction="pas"/>
<pin name="IO16" x="-17.78" y="-19.05" length="middle" direction="pas"/>
<pin name="IO17" x="-17.78" y="-21.59" length="middle" direction="pas"/>
<pin name="IO18" x="-17.78" y="-24.13" length="middle" direction="pas"/>
<pin name="GND" x="-17.78" y="-26.67" length="middle" direction="pas"/>
<pin name="IO19/USB_D-" x="17.78" y="26.67" length="middle" direction="pas" rot="R180"/>
<pin name="IO20/USB_D+" x="17.78" y="24.13" length="middle" direction="pas" rot="R180"/>
<pin name="IO21" x="17.78" y="21.59" length="middle" direction="pas" rot="R180"/>
<pin name="IO35/PSRAM" x="17.78" y="19.05" length="middle" direction="pas" rot="R180"/>
<pin name="IO36/PSRAM" x="17.78" y="16.51" length="middle" direction="pas" rot="R180"/>
<pin name="IO37/PSRAM" x="17.78" y="13.97" length="middle" direction="pas" rot="R180"/>
<pin name="IO38" x="17.78" y="11.43" length="middle" direction="pas" rot="R180"/>
<pin name="IO39" x="17.78" y="8.89" length="middle" direction="pas" rot="R180"/>
<pin name="IO40" x="17.78" y="6.35" length="middle" direction="pas" rot="R180"/>
<pin name="IO41" x="17.78" y="3.81" length="middle" direction="pas" rot="R180"/>
<pin name="IO42" x="17.78" y="1.27" length="middle" direction="pas" rot="R180"/>
<pin name="TXD0/IO43" x="17.78" y="-1.27" length="middle" direction="pas" rot="R180"/>
<pin name="RXD0/IO44" x="17.78" y="-3.81" length="middle" direction="pas" rot="R180"/>
<pin name="IO45" x="17.78" y="-6.35" length="middle" direction="pas" rot="R180"/>
<pin name="IO46" x="17.78" y="-8.89" length="middle" direction="pas" rot="R180"/>
<pin name="IO47" x="17.78" y="-11.43" length="middle" direction="pas" rot="R180"/>
<pin name="IO48" x="17.78" y="-13.97" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="USB-C">
<wire x1="-15.24" y1="-7.62" x2="15.24" y2="-7.62" width="0.254" layer="94"/>
<wire x1="15.24" y1="-7.62" x2="15.24" y2="7.62" width="0.254" layer="94"/>
<wire x1="15.24" y1="7.62" x2="-15.24" y2="7.62" width="0.254" layer="94"/>
<wire x1="-15.24" y1="7.62" x2="-15.24" y2="-7.62" width="0.254" layer="94"/>
<text x="-15.24" y="8.89" size="1.778" layer="95">&gt;NAME</text>
<text x="-15.24" y="-10.62" size="1.778" layer="96">&gt;VALUE</text>
<text x="0" y="0" size="1.27" layer="97" align="center">USB-C</text>
<pin name="VBUS" x="-20.32" y="5.08" length="middle" direction="pas"/>
<pin name="CC1" x="-20.32" y="2.54" length="middle" direction="pas"/>
<pin name="CC2" x="-20.32" y="0" length="middle" direction="pas"/>
<pin name="D+" x="-20.32" y="-2.54" length="middle" direction="pas"/>
<pin name="D-" x="-20.32" y="-5.08" length="middle" direction="pas"/>
<pin name="GND" x="20.32" y="5.08" length="middle" direction="pas" rot="R180"/>
<pin name="SHIELD" x="20.32" y="2.54" length="middle" direction="pas" rot="R180"/>
<pin name="NC_SBU1" x="20.32" y="0" length="middle" direction="pas" rot="R180"/>
<pin name="NC_SBU2" x="20.32" y="-2.54" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="LDO">
<wire x1="-10.16" y1="-5.08" x2="10.16" y2="-5.08" width="0.254" layer="94"/>
<wire x1="10.16" y1="-5.08" x2="10.16" y2="5.08" width="0.254" layer="94"/>
<wire x1="10.16" y1="5.08" x2="-10.16" y2="5.08" width="0.254" layer="94"/>
<wire x1="-10.16" y1="5.08" x2="-10.16" y2="-5.08" width="0.254" layer="94"/>
<text x="-10.16" y="6.35" size="1.778" layer="95">&gt;NAME</text>
<text x="-10.16" y="-8.08" size="1.778" layer="96">&gt;VALUE</text>
<text x="0" y="0" size="1.27" layer="97" align="center">LDO</text>
<pin name="VIN" x="-15.24" y="2.54" length="middle" direction="pas"/>
<pin name="EN" x="-15.24" y="0" length="middle" direction="pas"/>
<pin name="GND" x="-15.24" y="-2.54" length="middle" direction="pas"/>
<pin name="VOUT" x="15.24" y="2.54" length="middle" direction="pas" rot="R180"/>
<pin name="NC" x="15.24" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="MAX98357A">
<wire x1="-17.78" y1="-7.62" x2="17.78" y2="-7.62" width="0.254" layer="94"/>
<wire x1="17.78" y1="-7.62" x2="17.78" y2="7.62" width="0.254" layer="94"/>
<wire x1="17.78" y1="7.62" x2="-17.78" y2="7.62" width="0.254" layer="94"/>
<wire x1="-17.78" y1="7.62" x2="-17.78" y2="-7.62" width="0.254" layer="94"/>
<text x="-17.78" y="8.89" size="1.778" layer="95">&gt;NAME</text>
<text x="-17.78" y="-10.62" size="1.778" layer="96">&gt;VALUE</text>
<text x="0" y="0" size="1.27" layer="97" align="center">I2S AMP</text>
<pin name="DIN" x="-22.86" y="5.08" length="middle" direction="pas"/>
<pin name="BCLK" x="-22.86" y="2.54" length="middle" direction="pas"/>
<pin name="LRCLK" x="-22.86" y="0" length="middle" direction="pas"/>
<pin name="SD_MODE" x="-22.86" y="-2.54" length="middle" direction="pas"/>
<pin name="GAIN_SLOT" x="-22.86" y="-5.08" length="middle" direction="pas"/>
<pin name="VDD" x="22.86" y="5.08" length="middle" direction="pas" rot="R180"/>
<pin name="OUTP" x="22.86" y="2.54" length="middle" direction="pas" rot="R180"/>
<pin name="OUTN" x="22.86" y="0" length="middle" direction="pas" rot="R180"/>
<pin name="GND" x="22.86" y="-2.54" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="PDM_MIC">
<wire x1="-10.16" y1="-5.08" x2="10.16" y2="-5.08" width="0.254" layer="94"/>
<wire x1="10.16" y1="-5.08" x2="10.16" y2="5.08" width="0.254" layer="94"/>
<wire x1="10.16" y1="5.08" x2="-10.16" y2="5.08" width="0.254" layer="94"/>
<wire x1="-10.16" y1="5.08" x2="-10.16" y2="-5.08" width="0.254" layer="94"/>
<text x="-10.16" y="6.35" size="1.778" layer="95">&gt;NAME</text>
<text x="-10.16" y="-8.08" size="1.778" layer="96">&gt;VALUE</text>
<text x="0" y="0" size="1.27" layer="97" align="center">PDM MIC</text>
<pin name="VDD" x="-15.24" y="2.54" length="middle" direction="pas"/>
<pin name="GND" x="-15.24" y="0" length="middle" direction="pas"/>
<pin name="L/R" x="-15.24" y="-2.54" length="middle" direction="pas"/>
<pin name="CLK" x="15.24" y="2.54" length="middle" direction="pas" rot="R180"/>
<pin name="DATA" x="15.24" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="SWITCH">
<wire x1="-3.81" y1="-2.54" x2="3.81" y2="-2.54" width="0.254" layer="94"/>
<wire x1="3.81" y1="-2.54" x2="3.81" y2="2.54" width="0.254" layer="94"/>
<wire x1="3.81" y1="2.54" x2="-3.81" y2="2.54" width="0.254" layer="94"/>
<wire x1="-3.81" y1="2.54" x2="-3.81" y2="-2.54" width="0.254" layer="94"/>
<text x="-3.81" y="3.81" size="1.778" layer="95">&gt;NAME</text>
<text x="-3.81" y="-5.54" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1" x="-8.89" y="0" length="middle" direction="pas"/>
<pin name="2" x="8.89" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="SRV05-4">
<wire x1="-7.62" y1="-6.35" x2="7.62" y2="-6.35" width="0.254" layer="94"/>
<wire x1="7.62" y1="-6.35" x2="7.62" y2="6.35" width="0.254" layer="94"/>
<wire x1="7.62" y1="6.35" x2="-7.62" y2="6.35" width="0.254" layer="94"/>
<wire x1="-7.62" y1="6.35" x2="-7.62" y2="-6.35" width="0.254" layer="94"/>
<text x="-7.62" y="7.62" size="1.778" layer="95">&gt;NAME</text>
<text x="-7.62" y="-9.35" size="1.778" layer="96">&gt;VALUE</text>
<text x="0" y="0" size="1.27" layer="97" align="center">ESD</text>
<pin name="IO1" x="-12.7" y="3.81" length="middle" direction="pas"/>
<pin name="IO2" x="-12.7" y="1.27" length="middle" direction="pas"/>
<pin name="IO3" x="-12.7" y="-1.27" length="middle" direction="pas"/>
<pin name="IO4" x="-12.7" y="-3.81" length="middle" direction="pas"/>
<pin name="VCC" x="12.7" y="3.81" length="middle" direction="pas" rot="R180"/>
<pin name="GND" x="12.7" y="1.27" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="TERM2">
<wire x1="-3.81" y1="-3.81" x2="3.81" y2="-3.81" width="0.254" layer="94"/>
<wire x1="3.81" y1="-3.81" x2="3.81" y2="3.81" width="0.254" layer="94"/>
<wire x1="3.81" y1="3.81" x2="-3.81" y2="3.81" width="0.254" layer="94"/>
<wire x1="-3.81" y1="3.81" x2="-3.81" y2="-3.81" width="0.254" layer="94"/>
<text x="-3.81" y="5.08" size="1.778" layer="95">&gt;NAME</text>
<text x="-3.81" y="-6.81" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1" x="-8.89" y="1.27" length="middle" direction="pas"/>
<pin name="2" x="-8.89" y="-1.27" length="middle" direction="pas"/>
</symbol>
<symbol name="R2">
<wire x1="-3.81" y1="-2.54" x2="3.81" y2="-2.54" width="0.254" layer="94"/>
<wire x1="3.81" y1="-2.54" x2="3.81" y2="2.54" width="0.254" layer="94"/>
<wire x1="3.81" y1="2.54" x2="-3.81" y2="2.54" width="0.254" layer="94"/>
<wire x1="-3.81" y1="2.54" x2="-3.81" y2="-2.54" width="0.254" layer="94"/>
<text x="-3.81" y="3.81" size="1.778" layer="95">&gt;NAME</text>
<text x="-3.81" y="-5.54" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1" x="-8.89" y="0" length="middle" direction="pas"/>
<pin name="2" x="8.89" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
<symbol name="C2">
<wire x1="-3.81" y1="-2.54" x2="3.81" y2="-2.54" width="0.254" layer="94"/>
<wire x1="3.81" y1="-2.54" x2="3.81" y2="2.54" width="0.254" layer="94"/>
<wire x1="3.81" y1="2.54" x2="-3.81" y2="2.54" width="0.254" layer="94"/>
<wire x1="-3.81" y1="2.54" x2="-3.81" y2="-2.54" width="0.254" layer="94"/>
<text x="-3.81" y="3.81" size="1.778" layer="95">&gt;NAME</text>
<text x="-3.81" y="-5.54" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1" x="-8.89" y="0" length="middle" direction="pas"/>
<pin name="2" x="8.89" y="0" length="middle" direction="pas" rot="R180"/>
</symbol>
</symbols>
<devicesets>
<deviceset name="ESP32-S3-WROOM-1-N8R8" prefix="U">
<gates>
<gate name="G$1" symbol="ESP32-S3-WROOM-1" x="0" y="0"/>
</gates>
<devices>
<device name="" package="ESP32-S3-WROOM-1">
<connects>
<connect gate="G$1" pin="3V3" pad="2"/>
<connect gate="G$1" pin="EN" pad="3"/>
<connect gate="G$1" pin="IO4" pad="4"/>
<connect gate="G$1" pin="IO5" pad="5"/>
<connect gate="G$1" pin="IO6" pad="6"/>
<connect gate="G$1" pin="IO7" pad="7"/>
<connect gate="G$1" pin="IO15" pad="8"/>
<connect gate="G$1" pin="IO16" pad="9"/>
<connect gate="G$1" pin="IO17" pad="10"/>
<connect gate="G$1" pin="IO18" pad="11"/>
<connect gate="G$1" pin="IO8" pad="12"/>
<connect gate="G$1" pin="IO19/USB_D-" pad="13"/>
<connect gate="G$1" pin="IO20/USB_D+" pad="14"/>
<connect gate="G$1" pin="IO3" pad="15"/>
<connect gate="G$1" pin="IO46" pad="16"/>
<connect gate="G$1" pin="IO9" pad="17"/>
<connect gate="G$1" pin="IO10" pad="18"/>
<connect gate="G$1" pin="IO11" pad="19"/>
<connect gate="G$1" pin="IO12" pad="20"/>
<connect gate="G$1" pin="IO13" pad="21"/>
<connect gate="G$1" pin="IO14" pad="22"/>
<connect gate="G$1" pin="IO21" pad="23"/>
<connect gate="G$1" pin="IO47" pad="24"/>
<connect gate="G$1" pin="IO48" pad="25"/>
<connect gate="G$1" pin="IO45" pad="26"/>
<connect gate="G$1" pin="IO0" pad="27"/>
<connect gate="G$1" pin="IO35/PSRAM" pad="28"/>
<connect gate="G$1" pin="IO36/PSRAM" pad="29"/>
<connect gate="G$1" pin="IO37/PSRAM" pad="30"/>
<connect gate="G$1" pin="IO38" pad="31"/>
<connect gate="G$1" pin="IO39" pad="32"/>
<connect gate="G$1" pin="IO40" pad="33"/>
<connect gate="G$1" pin="IO41" pad="34"/>
<connect gate="G$1" pin="IO42" pad="35"/>
<connect gate="G$1" pin="RXD0/IO44" pad="36"/>
<connect gate="G$1" pin="TXD0/IO43" pad="37"/>
<connect gate="G$1" pin="IO2" pad="38"/>
<connect gate="G$1" pin="IO1" pad="39"/>
<connect gate="G$1" pin="GND" pad="1 40 41 41@2 41@3 41@4 41@5 41@6 41@7 41@8 41@9 41@10 41@11 41@12 41@13" route="any"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="ESP32-S3-WROOM-1-N8R8"/><attribute name="LCSC" value="C2913201"/><attribute name="MANUFACTURER" value="Espressif"/><attribute name="DESCRIPTION" value="Wi-Fi module, 8 MB flash, 8 MB octal PSRAM"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="USB4110-GF-A" prefix="J">
<gates>
<gate name="G$1" symbol="USB-C" x="0" y="0"/>
</gates>
<devices>
<device name="" package="USB-C_GCT_USB4110">
<connects>
<connect gate="G$1" pin="VBUS" pad="A4 A9 B4 B9" route="any"/>
<connect gate="G$1" pin="GND" pad="A1 A12 B1 B12" route="any"/>
<connect gate="G$1" pin="CC1" pad="A5"/>
<connect gate="G$1" pin="CC2" pad="B5"/>
<connect gate="G$1" pin="D+" pad="A6 B6" route="any"/>
<connect gate="G$1" pin="D-" pad="A7 B7" route="any"/>
<connect gate="G$1" pin="NC_SBU1" pad="A8"/>
<connect gate="G$1" pin="NC_SBU2" pad="B8"/>
<connect gate="G$1" pin="SHIELD" pad="SH SH@2 SH@3 SH@4" route="any"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="USB4110-GF-A"/><attribute name="LCSC" value="C5143397"/><attribute name="MANUFACTURER" value="GCT"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="AP2112K-3.3" prefix="U" uservalue="yes">
<gates>
<gate name="G$1" symbol="LDO" x="0" y="0"/>
</gates>
<devices>
<device name="" package="SOT-23-5">
<connects>
<connect gate="G$1" pin="VIN" pad="1"/>
<connect gate="G$1" pin="GND" pad="2"/>
<connect gate="G$1" pin="EN" pad="3"/>
<connect gate="G$1" pin="NC" pad="4"/>
<connect gate="G$1" pin="VOUT" pad="5"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="AP2112K-3.3TRG1"/><attribute name="LCSC" value="C51118"/><attribute name="MANUFACTURER" value="Diodes Inc."/><attribute name="DESCRIPTION" value="3.3 V 600 mA LDO"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="MAX98357AETE+T" prefix="U" uservalue="yes">
<gates>
<gate name="G$1" symbol="MAX98357A" x="0" y="0"/>
</gates>
<devices>
<device name="" package="TQFN-16_3X3_EP1.23">
<connects>
<connect gate="G$1" pin="DIN" pad="1"/>
<connect gate="G$1" pin="GAIN_SLOT" pad="2"/>
<connect gate="G$1" pin="GND" pad="3 11 15 17" route="any"/>
<connect gate="G$1" pin="SD_MODE" pad="4"/>
<connect gate="G$1" pin="VDD" pad="7 8" route="any"/>
<connect gate="G$1" pin="OUTP" pad="9"/>
<connect gate="G$1" pin="OUTN" pad="10"/>
<connect gate="G$1" pin="LRCLK" pad="14"/>
<connect gate="G$1" pin="BCLK" pad="16"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="MAX98357AETE+T"/><attribute name="LCSC" value="C910544"/><attribute name="MANUFACTURER" value="Analog Devices / Maxim"/><attribute name="DESCRIPTION" value="I2S class-D mono amplifier"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="LMD3526T261-OAC03" prefix="MK" uservalue="yes">
<gates>
<gate name="G$1" symbol="PDM_MIC" x="0" y="0"/>
</gates>
<devices>
<device name="" package="LMD3526T">
<connects>
<connect gate="G$1" pin="VDD" pad="1"/>
<connect gate="G$1" pin="CLK" pad="2"/>
<connect gate="G$1" pin="DATA" pad="3"/>
<connect gate="G$1" pin="GND" pad="4 6" route="any"/>
<connect gate="G$1" pin="L/R" pad="5"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="LMD3526T261-OAC03"/><attribute name="LCSC" value="C7587899"/><attribute name="MANUFACTURER" value="LinkMems"/><attribute name="DESCRIPTION" value="PDM MEMS microphone, top port"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="B3U-1000P" prefix="SW" uservalue="yes">
<gates>
<gate name="G$1" symbol="SWITCH" x="0" y="0"/>
</gates>
<devices>
<device name="" package="SW_B3U-1000P">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="B3U-1000P"/><attribute name="LCSC" value="C231329"/><attribute name="MANUFACTURER" value="Omron"/><attribute name="DESCRIPTION" value="tactile switch 3 x 2.5 mm"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="SRV05-4" prefix="D" uservalue="yes">
<gates>
<gate name="G$1" symbol="SRV05-4" x="0" y="0"/>
</gates>
<devices>
<device name="" package="SOT-23-6">
<connects>
<connect gate="G$1" pin="IO1" pad="1"/>
<connect gate="G$1" pin="GND" pad="2"/>
<connect gate="G$1" pin="IO2" pad="3"/>
<connect gate="G$1" pin="IO3" pad="4"/>
<connect gate="G$1" pin="VCC" pad="5"/>
<connect gate="G$1" pin="IO4" pad="6"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="SRV05-4"/><attribute name="LCSC" value="C7420376"/><attribute name="MANUFACTURER" value="hongjiacheng"/><attribute name="DESCRIPTION" value="4-line ESD protection"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="AVX_9296_2P" prefix="J" uservalue="yes">
<gates>
<gate name="G$1" symbol="TERM2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="AVX9296-200_2P">
<connects>
<connect gate="G$1" pin="1" pad="1 1@2" route="any"/>
<connect gate="G$1" pin="2" pad="2 2@2" route="any"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="009296002202906"/><attribute name="LCSC" value="C5350089"/><attribute name="MANUFACTURER" value="Kyocera AVX"/><attribute name="DESCRIPTION" value="push-in wire terminal 2P, 20-26 AWG"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="R_0402_5P1k" prefix="R" uservalue="yes">
<gates>
<gate name="G$1" symbol="R2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="R_0402">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="0402WGF5101TCE"/><attribute name="LCSC" value="C25905"/><attribute name="MANUFACTURER" value="UNI-ROYAL"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="C_0805_22uF_25V" prefix="C" uservalue="yes">
<gates>
<gate name="G$1" symbol="C2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="C_0805">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="CL21A226MAQNNNE"/><attribute name="LCSC" value="C45783"/><attribute name="MANUFACTURER" value="Samsung"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="C_0402_1uF" prefix="C" uservalue="yes">
<gates>
<gate name="G$1" symbol="C2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="C_0402">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="CL05A105KA5NQNC"/><attribute name="LCSC" value="C52923"/><attribute name="MANUFACTURER" value="Samsung"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="C_0402_100nF" prefix="C" uservalue="yes">
<gates>
<gate name="G$1" symbol="C2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="C_0402">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="CL05B104KO5NNNC"/><attribute name="LCSC" value="C1525"/><attribute name="MANUFACTURER" value="Samsung"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="C_0603_22uF_6P3V" prefix="C" uservalue="yes">
<gates>
<gate name="G$1" symbol="C2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="C_0603">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="CL10A226MQ8NRNC"/><attribute name="LCSC" value="C59461"/><attribute name="MANUFACTURER" value="Samsung"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="R_0402_10k" prefix="R" uservalue="yes">
<gates>
<gate name="G$1" symbol="R2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="R_0402">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="0402WGF1002TCE"/><attribute name="LCSC" value="C25744"/><attribute name="MANUFACTURER" value="UNI-ROYAL"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="R_0402_1M" prefix="R" uservalue="yes">
<gates>
<gate name="G$1" symbol="R2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="R_0402">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="0402WGF1004TCE"/><attribute name="LCSC" value="C26083"/><attribute name="MANUFACTURER" value="UNI-ROYAL"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="C_0805_10uF_25V" prefix="C" uservalue="yes">
<gates>
<gate name="G$1" symbol="C2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="C_0805">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="CL21A106KAYNNNE"/><attribute name="LCSC" value="C15850"/><attribute name="MANUFACTURER" value="Samsung"/></technology>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="C_1206_100uF_6P3V" prefix="C" uservalue="yes">
<gates>
<gate name="G$1" symbol="C2" x="0" y="0"/>
</gates>
<devices>
<device name="" package="C_1206">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""><attribute name="MPN" value="CL31A107MQHNNNE"/><attribute name="LCSC" value="C15008"/><attribute name="MANUFACTURER" value="Samsung"/></technology>
</technologies>
</device>
</devices>
</deviceset>
</devicesets>
</library>
</libraries>
<attributes>
</attributes>
<variantdefs>
</variantdefs>
<classes>
<class number="0" name="default" width="0" drill="0">
</class>
<class number="1" name="power" width="0" drill="0">
</class>
</classes>
<parts>
<part name="J1" library="monban_oyadori" deviceset="USB4110-GF-A" device="" value="USB4110"/>
<part name="R1" library="monban_oyadori" deviceset="R_0402_5P1k" device="" value="5.1k"/>
<part name="R2" library="monban_oyadori" deviceset="R_0402_5P1k" device="" value="5.1k"/>
<part name="D2" library="monban_oyadori" deviceset="SRV05-4" device="" value="SRV05-4"/>
<part name="C9" library="monban_oyadori" deviceset="C_0805_22uF_25V" device="" value="22uF"/>
<part name="U2" library="monban_oyadori" deviceset="AP2112K-3.3" device="" value="AP2112K-3.3"/>
<part name="C1" library="monban_oyadori" deviceset="C_0402_1uF" device="" value="1uF"/>
<part name="C4" library="monban_oyadori" deviceset="C_0402_1uF" device="" value="1uF"/>
<part name="MK1" library="monban_oyadori" deviceset="LMD3526T261-OAC03" device="" value="LMD3526T261"/>
<part name="C8" library="monban_oyadori" deviceset="C_0402_100nF" device="" value="100nF"/>
<part name="SW1" library="monban_oyadori" deviceset="B3U-1000P" device="" value="BOOT"/>
<part name="U1" library="monban_oyadori" deviceset="ESP32-S3-WROOM-1-N8R8" device="" value="ESP32-S3-WROOM-1-N8R8"/>
<part name="C2" library="monban_oyadori" deviceset="C_0603_22uF_6P3V" device="" value="22uF"/>
<part name="C3" library="monban_oyadori" deviceset="C_0402_100nF" device="" value="100nF"/>
<part name="R3" library="monban_oyadori" deviceset="R_0402_10k" device="" value="10k"/>
<part name="C5" library="monban_oyadori" deviceset="C_0402_1uF" device="" value="1uF"/>
<part name="U3" library="monban_oyadori" deviceset="MAX98357AETE+T" device="" value="MAX98357A"/>
<part name="R8" library="monban_oyadori" deviceset="R_0402_1M" device="" value="1M"/>
<part name="C6" library="monban_oyadori" deviceset="C_0805_10uF_25V" device="" value="10uF"/>
<part name="C7" library="monban_oyadori" deviceset="C_0402_100nF" device="" value="100nF"/>
<part name="J5" library="monban_oyadori" deviceset="AVX_9296_2P" device="" value="SPEAKER"/>
<part name="J2" library="monban_oyadori" deviceset="AVX_9296_2P" device="" value="PWR"/>
<part name="J3" library="monban_oyadori" deviceset="AVX_9296_2P" device="" value="SERVO"/>
<part name="J4" library="monban_oyadori" deviceset="AVX_9296_2P" device="" value="PWR2"/>
<part name="C10" library="monban_oyadori" deviceset="C_1206_100uF_6P3V" device="" value="100uF"/>
</parts>
<sheets>
<sheet>
<plain>
<text x="5" y="200" size="3" layer="97">MONBAN wing board v1 - ESP32-S3-WROOM-1-N8R8, MAX98357A, LMD3526T261 (PDM, top port), USB-C 5 V + USB data</text>
<text x="5" y="193" size="2" layer="97">GPIO: IO1=I2S_DOUT, IO2=I2S_WS, IO3=I2S_BCLK, IO4=MIC_DATA, IO5=MIC_CLK, IO6=AMP_SD, IO7=SERVO1, IO8=SERVO2 (same as the XIAO build)</text>
<text x="5" y="188" size="2" layer="97">Push-in terminals (AVX 9296-200, AWG26): J2/J4 1 GND 2 +5V, J3 1 SERVO1 2 SERVO2, J5 speaker. SERVO3 not brought out.</text>
<text x="9.76" y="158.42" size="1.778" layer="97">J1  USB4110</text>
<text x="68.19" y="173.34" size="1.778" layer="97">R1  5.1k</text>
<text x="68.19" y="161.34" size="1.778" layer="97">R2  5.1k</text>
<text x="64.38" y="147.15" size="1.778" layer="97">D2  SRV05-4</text>
<text x="106.19" y="153.34" size="1.778" layer="97">C9  22uF</text>
<text x="107.84" y="170.88" size="1.778" layer="97">U2  AP2112K-3.3</text>
<text x="114.19" y="145.34" size="1.778" layer="97">C1  1uF</text>
<text x="114.19" y="131.34" size="1.778" layer="97">C4  1uF</text>
<text x="169.84" y="103.88" size="1.778" layer="97">MK1  LMD3526T261</text>
<text x="228.19" y="101.34" size="1.778" layer="97">C8  100nF</text>
<text x="21.19" y="79.34" size="1.778" layer="97">SW1  BOOT</text>
<text x="57.3" y="92.01" size="1.778" layer="97">U1  ESP32-S3-WROOM-1-N8R8</text>
<text x="21.19" y="103.34" size="1.778" layer="97">C2  22uF</text>
<text x="21.19" y="91.34" size="1.778" layer="97">C3  100nF</text>
<text x="114.19" y="103.34" size="1.778" layer="97">R3  10k</text>
<text x="114.19" y="91.34" size="1.778" layer="97">C5  1uF</text>
<text x="167.22" y="163.42" size="1.778" layer="97">U3  MAX98357A</text>
<text x="234.19" y="180.34" size="1.778" layer="97">R8  1M</text>
<text x="234.19" y="165.34" size="1.778" layer="97">C6  10uF</text>
<text x="234.19" y="150.34" size="1.778" layer="97">C7  100nF</text>
<text x="234.19" y="132.61" size="1.778" layer="97">J5  SPEAKER</text>
<text x="171.19" y="54.61" size="1.778" layer="97">J2  PWR</text>
<text x="203.19" y="54.61" size="1.778" layer="97">J3  SERVO</text>
<text x="235.19" y="54.61" size="1.778" layer="97">J4  PWR2</text>
<text x="106.19" y="133.34" size="1.778" layer="97">C10  100uF</text>
<wire x1="5" y1="115" x2="140" y2="115" width="0.1524" layer="98" style="shortdash"/>
<wire x1="140" y1="115" x2="140" y2="185" width="0.1524" layer="98" style="shortdash"/>
<wire x1="140" y1="185" x2="5" y2="185" width="0.1524" layer="98" style="shortdash"/>
<wire x1="5" y1="185" x2="5" y2="115" width="0.1524" layer="98" style="shortdash"/>
<text x="6.27" y="181.19" size="2.54" layer="97">USB-C 5 V in, ESD, 3.3 V LDO</text>
<wire x1="5" y1="20" x2="140" y2="20" width="0.1524" layer="98" style="shortdash"/>
<wire x1="140" y1="20" x2="140" y2="112" width="0.1524" layer="98" style="shortdash"/>
<wire x1="140" y1="112" x2="5" y2="112" width="0.1524" layer="98" style="shortdash"/>
<wire x1="5" y1="112" x2="5" y2="20" width="0.1524" layer="98" style="shortdash"/>
<text x="6.27" y="108.19" size="2.54" layer="97">ESP32-S3-WROOM-1, reset / boot</text>
<wire x1="150" y1="115" x2="260" y2="115" width="0.1524" layer="98" style="shortdash"/>
<wire x1="260" y1="115" x2="260" y2="185" width="0.1524" layer="98" style="shortdash"/>
<wire x1="260" y1="185" x2="150" y2="185" width="0.1524" layer="98" style="shortdash"/>
<wire x1="150" y1="185" x2="150" y2="115" width="0.1524" layer="98" style="shortdash"/>
<text x="151.27" y="181.19" size="2.54" layer="97">I2S amplifier and speaker</text>
<wire x1="150" y1="85" x2="260" y2="85" width="0.1524" layer="98" style="shortdash"/>
<wire x1="260" y1="85" x2="260" y2="112" width="0.1524" layer="98" style="shortdash"/>
<wire x1="260" y1="112" x2="150" y2="112" width="0.1524" layer="98" style="shortdash"/>
<wire x1="150" y1="112" x2="150" y2="85" width="0.1524" layer="98" style="shortdash"/>
<text x="151.27" y="108.19" size="2.54" layer="97">PDM microphone</text>
<wire x1="150" y1="15" x2="260" y2="15" width="0.1524" layer="98" style="shortdash"/>
<wire x1="260" y1="15" x2="260" y2="82" width="0.1524" layer="98" style="shortdash"/>
<wire x1="260" y1="82" x2="150" y2="82" width="0.1524" layer="98" style="shortdash"/>
<wire x1="150" y1="82" x2="150" y2="15" width="0.1524" layer="98" style="shortdash"/>
<text x="151.27" y="78.19" size="2.54" layer="97">Pusher terminals</text>
</plain>
<instances>
<instance part="J1" gate="G$1" x="25" y="150"/>
<instance part="R1" gate="G$1" x="72" y="170"/>
<instance part="R2" gate="G$1" x="72" y="158"/>
<instance part="D2" gate="G$1" x="72" y="140"/>
<instance part="C9" gate="G$1" x="110" y="150"/>
<instance part="U2" gate="G$1" x="118" y="165"/>
<instance part="C1" gate="G$1" x="118" y="142"/>
<instance part="C4" gate="G$1" x="118" y="128"/>
<instance part="MK1" gate="G$1" x="180" y="98"/>
<instance part="C8" gate="G$1" x="232" y="98"/>
<instance part="SW1" gate="G$1" x="25" y="76"/>
<instance part="U1" gate="G$1" x="70" y="62"/>
<instance part="C2" gate="G$1" x="25" y="100"/>
<instance part="C3" gate="G$1" x="25" y="88"/>
<instance part="R3" gate="G$1" x="118" y="100"/>
<instance part="C5" gate="G$1" x="118" y="88"/>
<instance part="U3" gate="G$1" x="185" y="155"/>
<instance part="R8" gate="G$1" x="238" y="177"/>
<instance part="C6" gate="G$1" x="238" y="162"/>
<instance part="C7" gate="G$1" x="238" y="147"/>
<instance part="J5" gate="G$1" x="238" y="128"/>
<instance part="J2" gate="G$1" x="175" y="50"/>
<instance part="J3" gate="G$1" x="207" y="50"/>
<instance part="J4" gate="G$1" x="239" y="50"/>
<instance part="C10" gate="G$1" x="110" y="130"/>
</instances>
<busses>
</busses>
<nets>
<net name="+5V" class="1">
<segment>
<pinref part="J1" gate="G$1" pin="VBUS"/>
<wire x1="4.68" y1="155.08" x2="2.14" y2="155.08" width="0.1524" layer="91"/>
<label x="2.14" y="155.08" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="D2" gate="G$1" pin="VCC"/>
<wire x1="84.7" y1="143.81" x2="87.24" y2="143.81" width="0.1524" layer="91"/>
<label x="87.24" y="143.81" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C9" gate="G$1" pin="1"/>
<wire x1="101.11" y1="150" x2="98.57" y2="150" width="0.1524" layer="91"/>
<label x="98.57" y="150" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U2" gate="G$1" pin="VIN"/>
<wire x1="102.76" y1="167.54" x2="100.22" y2="167.54" width="0.1524" layer="91"/>
<label x="100.22" y="167.54" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U2" gate="G$1" pin="EN"/>
<wire x1="102.76" y1="165" x2="100.22" y2="165" width="0.1524" layer="91"/>
<label x="100.22" y="165" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C1" gate="G$1" pin="1"/>
<wire x1="109.11" y1="142" x2="106.57" y2="142" width="0.1524" layer="91"/>
<label x="106.57" y="142" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U3" gate="G$1" pin="VDD"/>
<wire x1="207.86" y1="160.08" x2="210.4" y2="160.08" width="0.1524" layer="91"/>
<label x="210.4" y="160.08" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C6" gate="G$1" pin="1"/>
<wire x1="229.11" y1="162" x2="226.57" y2="162" width="0.1524" layer="91"/>
<label x="226.57" y="162" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C7" gate="G$1" pin="1"/>
<wire x1="229.11" y1="147" x2="226.57" y2="147" width="0.1524" layer="91"/>
<label x="226.57" y="147" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="J2" gate="G$1" pin="2"/>
<wire x1="166.11" y1="48.73" x2="163.57" y2="48.73" width="0.1524" layer="91"/>
<label x="163.57" y="48.73" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="J4" gate="G$1" pin="2"/>
<wire x1="230.11" y1="48.73" x2="227.57" y2="48.73" width="0.1524" layer="91"/>
<label x="227.57" y="48.73" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C10" gate="G$1" pin="1"/>
<wire x1="101.11" y1="130" x2="98.57" y2="130" width="0.1524" layer="91"/>
<label x="98.57" y="130" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="GND" class="1">
<segment>
<pinref part="J1" gate="G$1" pin="GND"/>
<wire x1="45.32" y1="155.08" x2="47.86" y2="155.08" width="0.1524" layer="91"/>
<label x="47.86" y="155.08" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="J1" gate="G$1" pin="SHIELD"/>
<wire x1="45.32" y1="152.54" x2="47.86" y2="152.54" width="0.1524" layer="91"/>
<label x="47.86" y="152.54" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="R1" gate="G$1" pin="2"/>
<wire x1="80.89" y1="170" x2="83.43" y2="170" width="0.1524" layer="91"/>
<label x="83.43" y="170" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="R2" gate="G$1" pin="2"/>
<wire x1="80.89" y1="158" x2="83.43" y2="158" width="0.1524" layer="91"/>
<label x="83.43" y="158" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="D2" gate="G$1" pin="GND"/>
<wire x1="84.7" y1="141.27" x2="87.24" y2="141.27" width="0.1524" layer="91"/>
<label x="87.24" y="141.27" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C9" gate="G$1" pin="2"/>
<wire x1="118.89" y1="150" x2="121.43" y2="150" width="0.1524" layer="91"/>
<label x="121.43" y="150" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="U2" gate="G$1" pin="GND"/>
<wire x1="102.76" y1="162.46" x2="100.22" y2="162.46" width="0.1524" layer="91"/>
<label x="100.22" y="162.46" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C1" gate="G$1" pin="2"/>
<wire x1="126.89" y1="142" x2="129.43" y2="142" width="0.1524" layer="91"/>
<label x="129.43" y="142" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C4" gate="G$1" pin="2"/>
<wire x1="126.89" y1="128" x2="129.43" y2="128" width="0.1524" layer="91"/>
<label x="129.43" y="128" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="MK1" gate="G$1" pin="GND"/>
<wire x1="164.76" y1="98" x2="162.22" y2="98" width="0.1524" layer="91"/>
<label x="162.22" y="98" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="MK1" gate="G$1" pin="L/R"/>
<wire x1="164.76" y1="95.46" x2="162.22" y2="95.46" width="0.1524" layer="91"/>
<label x="162.22" y="95.46" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C8" gate="G$1" pin="2"/>
<wire x1="240.89" y1="98" x2="243.43" y2="98" width="0.1524" layer="91"/>
<label x="243.43" y="98" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="SW1" gate="G$1" pin="2"/>
<wire x1="33.89" y1="76" x2="36.43" y2="76" width="0.1524" layer="91"/>
<label x="36.43" y="76" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="U1" gate="G$1" pin="GND"/>
<wire x1="52.22" y1="35.33" x2="49.68" y2="35.33" width="0.1524" layer="91"/>
<label x="49.68" y="35.33" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C2" gate="G$1" pin="2"/>
<wire x1="33.89" y1="100" x2="36.43" y2="100" width="0.1524" layer="91"/>
<label x="36.43" y="100" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C3" gate="G$1" pin="2"/>
<wire x1="33.89" y1="88" x2="36.43" y2="88" width="0.1524" layer="91"/>
<label x="36.43" y="88" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C5" gate="G$1" pin="2"/>
<wire x1="126.89" y1="88" x2="129.43" y2="88" width="0.1524" layer="91"/>
<label x="129.43" y="88" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="U3" gate="G$1" pin="GND"/>
<wire x1="207.86" y1="152.46" x2="210.4" y2="152.46" width="0.1524" layer="91"/>
<label x="210.4" y="152.46" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C6" gate="G$1" pin="2"/>
<wire x1="246.89" y1="162" x2="249.43" y2="162" width="0.1524" layer="91"/>
<label x="249.43" y="162" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C7" gate="G$1" pin="2"/>
<wire x1="246.89" y1="147" x2="249.43" y2="147" width="0.1524" layer="91"/>
<label x="249.43" y="147" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="J2" gate="G$1" pin="1"/>
<wire x1="166.11" y1="51.27" x2="163.57" y2="51.27" width="0.1524" layer="91"/>
<label x="163.57" y="51.27" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="J4" gate="G$1" pin="1"/>
<wire x1="230.11" y1="51.27" x2="227.57" y2="51.27" width="0.1524" layer="91"/>
<label x="227.57" y="51.27" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C10" gate="G$1" pin="2"/>
<wire x1="118.89" y1="130" x2="121.43" y2="130" width="0.1524" layer="91"/>
<label x="121.43" y="130" size="1.27" layer="95"/>
</segment>
</net>
<net name="CC1" class="0">
<segment>
<pinref part="J1" gate="G$1" pin="CC1"/>
<wire x1="4.68" y1="152.54" x2="2.14" y2="152.54" width="0.1524" layer="91"/>
<label x="2.14" y="152.54" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="R1" gate="G$1" pin="1"/>
<wire x1="63.11" y1="170" x2="60.57" y2="170" width="0.1524" layer="91"/>
<label x="60.57" y="170" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="CC2" class="0">
<segment>
<pinref part="J1" gate="G$1" pin="CC2"/>
<wire x1="4.68" y1="150" x2="2.14" y2="150" width="0.1524" layer="91"/>
<label x="2.14" y="150" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="R2" gate="G$1" pin="1"/>
<wire x1="63.11" y1="158" x2="60.57" y2="158" width="0.1524" layer="91"/>
<label x="60.57" y="158" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="USB_DP" class="0">
<segment>
<pinref part="J1" gate="G$1" pin="D+"/>
<wire x1="4.68" y1="147.46" x2="2.14" y2="147.46" width="0.1524" layer="91"/>
<label x="2.14" y="147.46" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="D2" gate="G$1" pin="IO1"/>
<wire x1="59.3" y1="143.81" x2="56.76" y2="143.81" width="0.1524" layer="91"/>
<label x="56.76" y="143.81" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U1" gate="G$1" pin="IO20/USB_D+"/>
<wire x1="87.78" y1="86.13" x2="90.32" y2="86.13" width="0.1524" layer="91"/>
<label x="90.32" y="86.13" size="1.27" layer="95"/>
</segment>
</net>
<net name="USB_DN" class="0">
<segment>
<pinref part="J1" gate="G$1" pin="D-"/>
<wire x1="4.68" y1="144.92" x2="2.14" y2="144.92" width="0.1524" layer="91"/>
<label x="2.14" y="144.92" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="D2" gate="G$1" pin="IO4"/>
<wire x1="59.3" y1="136.19" x2="56.76" y2="136.19" width="0.1524" layer="91"/>
<label x="56.76" y="136.19" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U1" gate="G$1" pin="IO19/USB_D-"/>
<wire x1="87.78" y1="88.67" x2="90.32" y2="88.67" width="0.1524" layer="91"/>
<label x="90.32" y="88.67" size="1.27" layer="95"/>
</segment>
</net>
<net name="+3V3" class="1">
<segment>
<pinref part="U2" gate="G$1" pin="VOUT"/>
<wire x1="133.24" y1="167.54" x2="135.78" y2="167.54" width="0.1524" layer="91"/>
<label x="135.78" y="167.54" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C4" gate="G$1" pin="1"/>
<wire x1="109.11" y1="128" x2="106.57" y2="128" width="0.1524" layer="91"/>
<label x="106.57" y="128" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="MK1" gate="G$1" pin="VDD"/>
<wire x1="164.76" y1="100.54" x2="162.22" y2="100.54" width="0.1524" layer="91"/>
<label x="162.22" y="100.54" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C8" gate="G$1" pin="1"/>
<wire x1="223.11" y1="98" x2="220.57" y2="98" width="0.1524" layer="91"/>
<label x="220.57" y="98" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U1" gate="G$1" pin="3V3"/>
<wire x1="52.22" y1="88.67" x2="49.68" y2="88.67" width="0.1524" layer="91"/>
<label x="49.68" y="88.67" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C2" gate="G$1" pin="1"/>
<wire x1="16.11" y1="100" x2="13.57" y2="100" width="0.1524" layer="91"/>
<label x="13.57" y="100" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="C3" gate="G$1" pin="1"/>
<wire x1="16.11" y1="88" x2="13.57" y2="88" width="0.1524" layer="91"/>
<label x="13.57" y="88" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="R3" gate="G$1" pin="1"/>
<wire x1="109.11" y1="100" x2="106.57" y2="100" width="0.1524" layer="91"/>
<label x="106.57" y="100" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="R8" gate="G$1" pin="1"/>
<wire x1="229.11" y1="177" x2="226.57" y2="177" width="0.1524" layer="91"/>
<label x="226.57" y="177" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="MIC_CLK" class="0">
<segment>
<pinref part="MK1" gate="G$1" pin="CLK"/>
<wire x1="195.24" y1="100.54" x2="197.78" y2="100.54" width="0.1524" layer="91"/>
<label x="197.78" y="100.54" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="U1" gate="G$1" pin="IO5"/>
<wire x1="52.22" y1="70.89" x2="49.68" y2="70.89" width="0.1524" layer="91"/>
<label x="49.68" y="70.89" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="MIC_DATA" class="0">
<segment>
<pinref part="MK1" gate="G$1" pin="DATA"/>
<wire x1="195.24" y1="98" x2="197.78" y2="98" width="0.1524" layer="91"/>
<label x="197.78" y="98" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="U1" gate="G$1" pin="IO4"/>
<wire x1="52.22" y1="73.43" x2="49.68" y2="73.43" width="0.1524" layer="91"/>
<label x="49.68" y="73.43" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="BOOT" class="0">
<segment>
<pinref part="SW1" gate="G$1" pin="1"/>
<wire x1="16.11" y1="76" x2="13.57" y2="76" width="0.1524" layer="91"/>
<label x="13.57" y="76" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U1" gate="G$1" pin="IO0"/>
<wire x1="52.22" y1="83.59" x2="49.68" y2="83.59" width="0.1524" layer="91"/>
<label x="49.68" y="83.59" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="EN" class="0">
<segment>
<pinref part="U1" gate="G$1" pin="EN"/>
<wire x1="52.22" y1="86.13" x2="49.68" y2="86.13" width="0.1524" layer="91"/>
<label x="49.68" y="86.13" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="R3" gate="G$1" pin="2"/>
<wire x1="126.89" y1="100" x2="129.43" y2="100" width="0.1524" layer="91"/>
<label x="129.43" y="100" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="C5" gate="G$1" pin="1"/>
<wire x1="109.11" y1="88" x2="106.57" y2="88" width="0.1524" layer="91"/>
<label x="106.57" y="88" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="I2S_DOUT" class="0">
<segment>
<pinref part="U1" gate="G$1" pin="IO1"/>
<wire x1="52.22" y1="81.05" x2="49.68" y2="81.05" width="0.1524" layer="91"/>
<label x="49.68" y="81.05" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U3" gate="G$1" pin="DIN"/>
<wire x1="162.14" y1="160.08" x2="159.6" y2="160.08" width="0.1524" layer="91"/>
<label x="159.6" y="160.08" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="I2S_WS" class="0">
<segment>
<pinref part="U1" gate="G$1" pin="IO2"/>
<wire x1="52.22" y1="78.51" x2="49.68" y2="78.51" width="0.1524" layer="91"/>
<label x="49.68" y="78.51" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U3" gate="G$1" pin="LRCLK"/>
<wire x1="162.14" y1="155" x2="159.6" y2="155" width="0.1524" layer="91"/>
<label x="159.6" y="155" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="I2S_BCLK" class="0">
<segment>
<pinref part="U1" gate="G$1" pin="IO3"/>
<wire x1="52.22" y1="75.97" x2="49.68" y2="75.97" width="0.1524" layer="91"/>
<label x="49.68" y="75.97" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U3" gate="G$1" pin="BCLK"/>
<wire x1="162.14" y1="157.54" x2="159.6" y2="157.54" width="0.1524" layer="91"/>
<label x="159.6" y="157.54" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="AMP_SD" class="0">
<segment>
<pinref part="U1" gate="G$1" pin="IO6"/>
<wire x1="52.22" y1="68.35" x2="49.68" y2="68.35" width="0.1524" layer="91"/>
<label x="49.68" y="68.35" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="U3" gate="G$1" pin="SD_MODE"/>
<wire x1="162.14" y1="152.46" x2="159.6" y2="152.46" width="0.1524" layer="91"/>
<label x="159.6" y="152.46" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="R8" gate="G$1" pin="2"/>
<wire x1="246.89" y1="177" x2="249.43" y2="177" width="0.1524" layer="91"/>
<label x="249.43" y="177" size="1.27" layer="95"/>
</segment>
</net>
<net name="SERVO1" class="0">
<segment>
<pinref part="U1" gate="G$1" pin="IO7"/>
<wire x1="52.22" y1="65.81" x2="49.68" y2="65.81" width="0.1524" layer="91"/>
<label x="49.68" y="65.81" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="J3" gate="G$1" pin="1"/>
<wire x1="198.11" y1="51.27" x2="195.57" y2="51.27" width="0.1524" layer="91"/>
<label x="195.57" y="51.27" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="SERVO2" class="0">
<segment>
<pinref part="U1" gate="G$1" pin="IO8"/>
<wire x1="52.22" y1="63.27" x2="49.68" y2="63.27" width="0.1524" layer="91"/>
<label x="49.68" y="63.27" size="1.27" layer="95" rot="R180"/>
</segment>
<segment>
<pinref part="J3" gate="G$1" pin="2"/>
<wire x1="198.11" y1="48.73" x2="195.57" y2="48.73" width="0.1524" layer="91"/>
<label x="195.57" y="48.73" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="SPK_POS" class="0">
<segment>
<pinref part="U3" gate="G$1" pin="OUTP"/>
<wire x1="207.86" y1="157.54" x2="210.4" y2="157.54" width="0.1524" layer="91"/>
<label x="210.4" y="157.54" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="J5" gate="G$1" pin="1"/>
<wire x1="229.11" y1="129.27" x2="226.57" y2="129.27" width="0.1524" layer="91"/>
<label x="226.57" y="129.27" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
<net name="SPK_NEG" class="0">
<segment>
<pinref part="U3" gate="G$1" pin="OUTN"/>
<wire x1="207.86" y1="155" x2="210.4" y2="155" width="0.1524" layer="91"/>
<label x="210.4" y="155" size="1.27" layer="95"/>
</segment>
<segment>
<pinref part="J5" gate="G$1" pin="2"/>
<wire x1="229.11" y1="126.73" x2="226.57" y2="126.73" width="0.1524" layer="91"/>
<label x="226.57" y="126.73" size="1.27" layer="95" rot="R180"/>
</segment>
</net>
</nets>
</sheet>
</sheets>
</schematic>
</drawing>
</eagle>
