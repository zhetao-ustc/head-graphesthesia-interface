//#include "stm32F10x.h"
//#include "delay.h"
//#include "UsartDma.h"
//#include <math.h>
//#include "Pointcontrol.h"
//#include "PIDab.h"
//void pointcontrol1(u16 PWMRatio1,u16 PWMRatio2,u32 dt1,u32 dt2)
//{
//		if(dt1!=0)
//		{
//					setPWM(PCA9685_Addr_1, 1, PWMRatio1); //触点1启动
//					setPWM(PCA9685_Addr_1, 2, PWMRatio2); //触点2关闭
//					delay_ms(dt1);
//					
//					setPWM(PCA9685_Addr_1, 1, 0); //触点1关闭
//					setPWM(PCA9685_Addr_1, 2, 0); //触点2关闭
//					delay_ms(dt2);
//					
////					setPWM(PCA9685_Addr_1, 1, PWMRatio2); //触点1关闭
////					setPWM(PCA9685_Addr_1, 2, PWMRatio1); //触点2启动		
////					delay_ms(dt1);
////					
////					setPWM(PCA9685_Addr_1, 1, 0); //触点1关闭
////					setPWM(PCA9685_Addr_1, 2, 0); //触点2关闭
////					delay_ms(dt2);	
//		}
//		if(dt1==0)
//		{
//					setPWM(PCA9685_Addr_1, 1, 0); //触点1启动
//					setPWM(PCA9685_Addr_1, 2, 0); //触点2关闭
//		}
//}
//		