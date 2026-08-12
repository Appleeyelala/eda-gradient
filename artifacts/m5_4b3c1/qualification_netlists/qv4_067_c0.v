module v4src_qv4_067(pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; assign y = (!pi0 & !pi1 & !pi2 & !pi3) | (pi0 & pi1 & !pi2 & !pi3) | (!pi0 & pi1 & pi2 & !pi3) | (!pi0 & !pi1 & !pi2 & pi3) | (!pi0 & !pi1 & pi2 & pi3); endmodule
module qv4_067_c0(pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; wire q; v4src_qv4_067 u_source(pi0,pi1,pi2,pi3,q); assign y = q; endmodule
