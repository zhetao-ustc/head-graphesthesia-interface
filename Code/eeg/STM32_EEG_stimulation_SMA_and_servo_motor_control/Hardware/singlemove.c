#include "singlemove.h"                  // Device header
#include "myPCA9685.h"
#include "myusart.h"
#include "mymux.h"

//extern uint8_t move_state=0;
char cmd=0,lock=0;
uint16_t AD_data[40]={0};
uint8_t PWM_source[40]={0};
uint8_t PWM_number[40]={0};
// **向上运动**
void Move_Up(void) 
{
    stopPWM(); // 先停止当前运动
    setPWM(PCA9685_Addr_1, 1, 2000); // 触点向上
	    setPWM(PCA9685_Addr_1, 0, 0); // 触点向上
}

// **向下运动**
void Move_Down(void) 
{
    stopPWM(); // 先停止当前运动
    setPWM(PCA9685_Addr_1, 0, 2000); // 触点向下
	    setPWM(PCA9685_Addr_1, 1, 0); // 触点向下
}


// **停止 PWM 输出**
void stopPWM(void) 
{
  uint8_t i=0;
	for(i=0;i<15;i++)
	{
		setPWM(PCA9685_Addr_1, i, 0); // 停止通道 0-15
		setPWM(PCA9685_Addr_2, i, 0); // 停止通道 0-15
		setPWM(PCA9685_Addr_3, i, 0); // 停止通道 0-15
		setPWM(PCA9685_Addr_4, i, 0); // 停止通道 0-15
		setPWM(PCA9685_Addr_5, i, 0); // 停止通道 0-15
		setPWM(PCA9685_Addr_6, i, 0); // 停止通道 0-15
	}  
}

//传感器与触点的对应,需要实时更新
void AD_change(void)
{
	AD_data[0]=ADC_MUX_NUM[0];//4-1触点
  AD_data[1]=ADC_MUX_NUM[46];//4-2触点	
	AD_data[2]=ADC_MUX_NUM[43];//4-3触点
	AD_data[3]=ADC_MUX_NUM[40];//4-4触点
	AD_data[4]=ADC_MUX_NUM[37];//4-5触点
	
}

//传感器与振动触点的对应,需要实时更新，这里是舵机控制
void AD_vibrate_change(void)
{
//		AD_data[5]=(((Cmd[5])>> 4)*1000 + ((Cmd[5])& 0X0F)*100);
//		AD_data[6]=(((Cmd[6])>> 4)*1000 + ((Cmd[6])& 0X0F)*100);				
//		AD_data[7]=(((Cmd[7])>> 4)*1000 + ((Cmd[7])& 0X0F)*100);
//		AD_data[8]=(((Cmd[8])>> 4)*1000 + ((Cmd[8])& 0X0F)*100);		
//		AD_data[9]=(((Cmd[9])>> 4)*1000 + ((Cmd[9])& 0X0F)*100);	

//    	AD_data[5]=150*Cmd[1];
//			if(AD_data[5]<0){AD_data[5]=0;}
//			else if(AD_data[5]>1024){AD_data[5]=1024;}
	
//		  if(Cmd[1]==1){AD_data[5]=230;}
//	    else if(Cmd[1]==2){AD_data[5]=400;}
//		  else if(Cmd[1]==3){AD_data[5]=590;}
//			else if(Cmd[1]==4){AD_data[5]=770;}
//		  else if(Cmd[1]==5){AD_data[5]=950;}
//		  else if(Cmd[1]==6){AD_data[5]=100;}
			
		  if(Cmd[1]==1){AD_data[5]=220;}
	    else if(Cmd[1]==2){AD_data[5]=360;}
		  else if(Cmd[1]==3){AD_data[5]=600;}
			else if(Cmd[1]==4){AD_data[5]=770;}
		  else if(Cmd[1]==5){AD_data[5]=888;}
		  else if(Cmd[1]==6){AD_data[5]=100;}
//			AD_data[5]=((Cmd[1])>> 4)*1000 + ((Cmd[1])& 0X0F)*100;
	
}

//PWM驱动与触点的对应，不需要实时更新
void PWM_change_Init(void)
{
	PWM_source[0]=PCA9685_Addr_2;//4-1触点
  PWM_source[1]=PCA9685_Addr_3;//4-2触点	
	PWM_source[2]=PCA9685_Addr_3;//4-3触点
	PWM_source[3]=PCA9685_Addr_3;//4-4触点
	PWM_source[4]=PCA9685_Addr_3;//4-5触点
	PWM_number[0]=14;
	PWM_number[1]=0;
	PWM_number[2]=2;
	PWM_number[3]=4;
	PWM_number[4]=6;
	
}

//PWM驱动与触点的对应，不需要实时更新
void PWM_change_vibrate_Init(void)
{
	PWM_source[5]=PCA9685_Addr_6;//1触点
  PWM_source[6]=PCA9685_Addr_6;//2触点	
	PWM_source[7]=PCA9685_Addr_6;//3触点
	PWM_source[8]=PCA9685_Addr_6;//4触点
	PWM_source[9]=PCA9685_Addr_6;//5触点
	PWM_number[5]=15;
	PWM_number[6]=14;
	PWM_number[7]=13;
	PWM_number[8]=12;
	PWM_number[9]=11;
	
}

// **单步运动控制（仅使用简单的 if 判断）**
void singlemove(uint8_t cmd,uint8_t lock) {
   if(lock==1){
			if (cmd == GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_11)) {
					stopPWM();  // **状态相同，不动**
			} 
			else if (cmd > GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_11)) {
					setPWM(PCA9685_Addr_1, 0, 4000);  // **cmd=1, 传感器=0，向下运动**
					setPWM(PCA9685_Addr_1, 1, 0);  // **cmd=1, 传感器=0，向下运动**
			} 
			else if (cmd < GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_11)){
					setPWM(PCA9685_Addr_1, 1, 4000);  // **cmd=0, 传感器=1，向上运动**
					setPWM(PCA9685_Addr_1, 0, 0);  // **cmd=1, 传感器=0，向下运动**
			}
	 }
	 else if(lock==0){
		 stopPWM();
	 }
}

// **多步运动控制（仅使用简单的 if 判断）**
void mutilmove(uint8_t cmd,uint8_t target,uint8_t n,uint8_t lock) {
   if(lock==2){
			if (cmd == target) {
					stopPWM();  // **状态相同，不动**
			} 
			else if (cmd >target) {
					setPWM(PCA9685_Addr_1, n, 4000);  // **cmd=1, 传感器=0，向下运动**
					setPWM(PCA9685_Addr_1, n+1, 0);  // **cmd=1, 传感器=0，向下运动**
			} 
			else if (cmd < target){
					setPWM(PCA9685_Addr_1, n+1, 4000);  // **cmd=0, 传感器=1，向上运动**
					setPWM(PCA9685_Addr_1, n, 0);  // **cmd=1, 传感器=0，向下运动**
			}
	 }
	 else if(lock==1){
		 stopPWM();
	 }
}

//// **多步运动控制（仅使用简单的 if 判断）**
//void mutilmove_5(uint8_t cmd,uint8_t target,uint8_t n,uint8_t lock) {
//  cmd=cmd-0x02;
//	lock=lock-0x01;
//	if(lock==0x01){
//			if (cmd == target) {
//					stopPWM();  // **状态相同，不动**
//			} 
//			else if (cmd >target) {
//					setPWM(PCA9685_Addr_1, n, 4000);  // **cmd=1, 传感器=0，向下运动**
//					setPWM(PCA9685_Addr_1, n+1, 0);  // **cmd=1, 传感器=0，向下运动**
//			} 
//			else if (cmd < target){
//					setPWM(PCA9685_Addr_1, n+1, 4000);  // **cmd=0, 传感器=1，向上运动**
//					setPWM(PCA9685_Addr_1, n, 0);  // **cmd=1, 传感器=0，向下运动**
//			}
//	 }
//	 else if(lock==0x00){
//		 stopPWM();
//	 }
//}

// **多步运动控制（仅使用简单的 if 判断）**
void mutilmove_5(uint8_t cmd,uint8_t target,uint8_t pwm,uint8_t n,uint8_t lock) {
  cmd=cmd-0x02;
	lock=lock-0x01;
	if(lock==0x01){
			if (cmd == target) {
//					stopPWM();  // **状态相同，不动**
				//不能把所有的PWM一起stop 那样会导致无法驱动。应该是把自己停止。
					setPWM(pwm, n, 0);  
					setPWM(pwm, n+1, 0); 
			} 
			else if (cmd >target) {
					setPWM(pwm, n, 4000);  // **cmd=1, 传感器=0，向下运动**
					setPWM(pwm, n+1, 0);  // **cmd=1, 传感器=0，向下运动**
//				Serial_SendByte(0x11);
			} 
			else if (cmd < target){
					setPWM(pwm, n+1, 4000);  // **cmd=0, 传感器=1，向上运动**
					setPWM(pwm, n, 0);  // **cmd=1, 传感器=0，向下运动**
//					Serial_SendByte(0x00);
			}
	 }
	 else if(lock==0x00){
					setPWM(pwm, n, 0);  // 自己停止
					setPWM(pwm, n+1, 0); 
	 }
}

// **振动电机多步运动控制（仅使用简单的 if 判断）**
void mutilmove_5_vibrate(uint16_t cmd,uint8_t pwm,uint8_t n) {
	 	setPWM(pwm, n, cmd);  
}

//把5个数据目标值与当前值作对比，一一进行驱动
//5为SMA触点 6为换刀的微型舵机
void Move_5_control(void)
{
	uint8_t i=0;
  AD_change();
	AD_vibrate_change();
//	for(i=1;i<5;i++)
//	{
//		mutilmove_5(Cmd[i],AD_data[i],PWM_source[i],PWM_number[i],Lock[i]);
////    mutilmove_5_vibrate(AD_data[i+5],PWM_source[i+5], PWM_number[i+5]);
//	}
	mutilmove_5(Cmd[0],AD_data[4],PWM_source[4],PWM_number[4],Lock[0]);
	setPWM(PCA9685_Addr_6, 0, AD_data[5]);
}

