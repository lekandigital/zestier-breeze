export function addReflections(svg){
  const flare=(d,width,opacity)=>'<path d="'+d+'" stroke="white" stroke-width="'+width+'" opacity="'+opacity+'" stroke-linecap="round" fill="none"/>';
  svg.insertAdjacentHTML('beforeend',`
    <defs>
      <filter id="fine-focus"><feGaussianBlur stdDeviation="1.04"/></filter>
    </defs>
    <g class="fine-accents">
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
