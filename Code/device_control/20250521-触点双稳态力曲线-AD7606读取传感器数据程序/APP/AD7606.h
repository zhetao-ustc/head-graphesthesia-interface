#ifndef __AD7606_H
#define __AD7606_H
/*
	AD7606  <-------->  STM32f103C8T6
	5.0V    ----------  	5.0V		5V供电
	GND     ----------  	GND     	共地
	
	OS0		<---------      PA11		过采样选择：十进制取值范围[0,6]
	OS1		<---------      PA12		000->无；001->2；010->4；011->8；100->16；101->32；110->64；111->无效；
	OS2		<---------      PB0
	RESET   <---------  	PA8    		重置单片机       
	
	Rage    <---------      PB10			测量范围（1：正负10V；0：正负5V）
	CV      <---------      PB11			触发转换开关（短接CVA和CVB，8通道同时进行转换）
	SCLK(RD)<---------      PB5			时钟
	DA(DB7) --------->      PB6			转换完成数据输出A口（通道1、2、3、4）
	DB(DB8) --------->      PB7			转换完成数据输出B口（通道5、6、7、8）	
	CS      <---------  	PB8    		CS0（从机选择）
	BUSY    --------->  	PB9    		从机0转换完成标志位

*/
#define GPIO_BUSY 			    GPIOB				                        // AD7606_CV置低
#define AD7606_Range_10 		GPIO_SetBits(GPIOB, GPIO_Pin_10)				// AD7606输入范围10V
#define AD7606_Range_5 		    GPIO_ResetBits(GPIOB, GPIO_Pin_10)			// AD7606输入范围5V
#define AD7606_CV_H 			GPIO_SetBits(GPIOB, GPIO_Pin_11)				// AD7606_CV置高
#define AD7606_CV_L 			GPIO_ResetBits(GPIOB, GPIO_Pin_11)			// AD7606_CV置低
#define AD7606_CS_H		 		GPIO_SetBits(GPIOB, GPIO_Pin_8)				// 第x个片选置高
#define AD7606_CS_L				GPIO_ResetBits(GPIOB, GPIO_Pin_8)			// 第x个片选置低	
#define AD7606_SCLK_H 		    GPIO_SetBits(GPIOB, GPIO_Pin_5)		        // AD7606_SCLK置高
#define AD7606_SCLK_L 		    GPIO_ResetBits(GPIOB, GPIO_Pin_5)	        // AD7606_SCLK置低			   
#define IS_DoutA_HIGH			GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_6) 	== Bit_SET		// 判断DoutA电平：高电平返回1；低电平返回0
#define IS_DoutB_HIGH			GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_7) 	== Bit_SET		// 判断DoutB电平：高电平返回1；低电平返回0



extern u16 ADCdata[4*6][4];
extern u16 SampleData[8];
void AD7606_GPIO_Init(void);
void SENSORCTRL_GPIOInit(void);
void AD7606_SetRange(u8 Range);
void AD7606_SetOverSample(u8 OverSample);
void AD7606_Reset(void);
void AD7606_DeviceSample(u16 SampleData[8]);
void AD7606_DataGet(void);
//void AD7606_DeviceSample_AB(unsigned short SampleData[8]);
void AD7606_DeviceSample_AB(u16 SampleData[8]);
#endif
