// Long, soft blade-shaped reflections over the meadow. These are analytical
// curves, kept separate from the panel shading and the checkerboard test.
const blade=(d,color,opacity)=>'<path d="'+d+'" fill="'+color+'" opacity="'+opacity+'"/>';

export function addReflections(svg){
  const frost='#f0ffdb',lime='#d4f367',ice='#dcf9ff';
  const field=[
    ['M-6 781 Q18 786 25 828 Q16 796 -6 784Z',frost,.36],
    ['M43 890 Q42 849 18 829 Q39 855 45 886Z',lime,.57],
    ['M43 824 Q68 847 70 887 L76 887 Q66 845 43 824Z',lime,.55],
    ['M44 863 Q84 858 106 886 L98 886 Q83 859 44 863Z',frost,.48],
    ['M59 863 Q84 864 91 880 L86 877 Q80 866 59 863Z',ice,.49],
    ['M282 832 Q311 859 315 889 L312 888 Q310 860 282 832Z',lime,.28],
    ['M326 830 Q359 840 381 885 L370 871 Q359 847 326 830Z',frost,.22],
    ['M-9 986 Q37 1006 56 1021 Q25 998 -9 996Z',frost,.26],
    ['M-10 983 Q33 1007 55 1025 Q29 1002 -10 986Z',ice,.35],
    ['M159 1024 Q145 988 135 981 Q163 999 170 1024Z',lime,.28],
    ['M194 1024 Q185 1002 148 986 Q174 1002 187 1024Z',frost,.36],
    ['M195 1028 Q204 1003 223 997 Q210 1003 199 1028Z',lime,.35],
    ['M517 1003 Q498 957 438 877 Q481 916 526 1001Z',frost,.144],
    ['M494 1002 Q481 944 451 914 Q484 937 500 1000Z',lime,.11],
    ['M531 1003 Q561 938 594 928 Q555 953 541 1002Z',frost,.11],
    ['M486 1003 Q512 944 558 923 Q512 945 495 1001Z',frost,.11],
    ['M937 1002 Q907 941 872 926 Q897 940 944 1002Z',lime,.12],
    ['M1012 1002 Q973 933 944 927 Q978 955 1023 1002Z',frost,.133],
    ['M1132 978 Q1181 908 1254 866 Q1179 917 1139 978Z',frost,.082],
    ['M1327 979 Q1289 911 1250 877 Q1296 913 1334 979Z',lime,.088],
    ['M1391 927 Q1364 876 1296 850 Q1360 887 1391 927Z',frost,.059],
    ['M1397 978 Q1430 920 1515 972 Q1438 934 1407 978Z',lime,.196],
    ['M1392 1025 Q1395 982 1465 974 Q1416 987 1404 1025Z',frost,.223],
    ['M1508 1025 Q1508 904 1536 851 Q1518 901 1518 1025Z',lime,.51],
    ['M1529 986 Q1507 895 1485 886 Q1516 922 1529 986Z',lime,.52],
    ['M1482 833 Q1516 893 1528 895 Q1513 889 1482 833Z',frost,.27],
    ['M864 1024 Q862 945 841 908 Q865 950 871 1024Z',lime,.17],
    ['M1359 1024 Q1345 973 1346 910 Q1354 985 1366 1026Z',lime,.15]
  ];
  const flare=(d,width,opacity)=>'<path d="'+d+'" stroke="white" stroke-width="'+width+'" opacity="'+opacity+'" stroke-linecap="round" fill="none"/>';
  svg.insertAdjacentHTML('beforeend',`
    <defs><filter id="meadow-focus"><feGaussianBlur stdDeviation="1.42"/></filter>
      <filter id="fine-focus"><feGaussianBlur stdDeviation="1.04"/></filter>
    </defs>
    <g class="fine-accents">
      <g filter="url(#fine-focus)">${field.slice(0,7).map(b=>blade(...b)).join('')}</g>
      <g filter="url(#meadow-focus)">${field.slice(7).map(b=>blade(...b)).join('')}</g>
      <g filter="url(#fine-focus)" opacity=".74">
        ${flare('M51 34 Q61 29 87 29',1.75,.51)}
        ${flare('M330 32 Q350 32 356 53',2.1,.83)}
        ${flare('M330 29 Q350 30 360 51',1,.49)}
        ${flare('M324 126 Q334 130 335 140',1.4,.75)}
        ${flare('M64 134 Q68 125 79 125',1.6,.77)}
        ${flare('M313 745 Q321 751 324 759',1.6,.81)}
        ${flare('M65 788 Q70 798 85 798',1.77,.57)}
        ${flare('M55 816 Q71 839 107 829',1.24,.24)}
        ${flare('M1426 46 Q1433 42 1442 44',1.53,.92)}
        ${flare('M1440 83 Q1452 79 1455 72',1.57,.72)}
        ${flare('M1072 99 Q1083 100 1088 108',2.61,.82)}
        ${flare('M1074 273 Q1086 274 1090 286',1.4,.82)}
        ${flare('M1430 107 Q1454 103 1460 120',3.4,.85)}
        ${flare('M1135 106 Q1117 108 1113 122',2.27,.78)}
        ${flare('M1116 824 Q1126 835 1147 830',1.73,.68)}
        ${flare('M326 889 Q353 884 357 906',1.8,.66)}
      </g>
    </g>`);
}
