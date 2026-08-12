module d3v3_src_qv3_006_1 (pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; assign y = (((!pi0 & !pi1 & !pi2 & !pi3) | ((pi0 & pi1 & pi2 & pi3) | ((!pi0 & !pi1 & pi2 & !pi3) | (!pi0 & pi1 & pi2 & pi3)))) | (pi0 & !pi1 & !pi2 & pi3)); endmodule
module qv3_006_c1 (pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; wire q; d3v3_src_qv3_006_1 u_source(pi0,pi1,pi2,pi3,q); assign y = q; endmodule
