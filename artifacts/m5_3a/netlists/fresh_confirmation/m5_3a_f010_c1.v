module fresh_source_m5_3a_f010_1 (pi0, pi1, pi2, pi3, y);
input pi0, pi1, pi2, pi3;
output y;
assign y = (((!pi0 & !pi1 & !pi2 & !pi3) | (pi0 & !pi1 & !pi2 & !pi3)) | ((!pi0 & pi1 & !pi2 & !pi3) | (!pi0 & !pi1 & pi2 & !pi3)));
endmodule

module m5_3a_f010_c1 (pi0, pi1, pi2, pi3, y);
input pi0, pi1, pi2, pi3;
output y;
wire q; 
fresh_source_m5_3a_f010_1 u_source (pi0, pi1, pi2, pi3, q);
wire c0;
wire c1;
assign c0 = q & pi0;
assign c1 = q | pi1;
assign y = c0 & c1;
endmodule

