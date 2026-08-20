#include "stm32f10x.h"
#include "AD7606.h"
#include "delay.h"
#include "UsartDma.h"
u16 P[6]= {GPIO_Pin_0, GPIO_Pin_1, GPIO_Pin_2, GPIO_Pin_3, GPIO_Pin_4, GPIO_Pin_5};
u16 ADCdata[4*6][4];
u16 SampleData[8];
//*	函 数 名: AD7606_GPIO_Init
//*	功能说明: 初始化AD7606所需要的GPIO口
//*	形    参: 无
//*	返 回 值: 无
void AD7606_GPIO_Init(void)
{
	GPIO_InitTypeDef GPIO_InitStructure;
	RCC_APB2PeriphClockCmd( RCC_APB2Periph_GPIOA | RCC_APB2Periph_GPIOB ,ENABLE); 

	//配置过采样率引脚 OS0 1 2 重置引脚 RESET
	GPIO_InitStructure.GPIO_Speed	=	GPIO_Speed_50MHz;
	GPIO_InitStructure.GPIO_Mode 	= 	GPIO_Mode_Out_PP;
	GPIO_InitStructure.GPIO_Pin		=	GPIO_Pin_11|GPIO_Pin_12|GPIO_Pin_8;	
	
	GPIO_Init(GPIOA, &GPIO_InitStructure);
	
	GPIO_InitStructure.GPIO_Speed	=	GPIO_Speed_50MHz;
	GPIO_InitStructure.GPIO_Mode 	= 	GPIO_Mode_Out_PP;
	GPIO_InitStructure.GPIO_Pin		=	GPIO_Pin_0;	
	
	GPIO_Init(GPIOB, &GPIO_InitStructure);
	
	//配置输出引脚Rage CV SCLK(RD) CS
	GPIO_InitStructure.GPIO_Speed	=	GPIO_Speed_50MHz;
	GPIO_InitStructure.GPIO_Mode 	= 	GPIO_Mode_Out_PP;
	GPIO_InitStructure.GPIO_Pin		=	GPIO_Pin_10|GPIO_Pin_11|GPIO_Pin_5|GPIO_Pin_8;	
	
	GPIO_Init(GPIOB, &GPIO_InitStructure);


	//配置读取数据引脚 DA(DB7) DB(DB8)
	GPIO_InitStructure.GPIO_Speed	=	GPIO_Speed_50MHz;
	GPIO_InitStructure.GPIO_Mode 	= 	GPIO_Mode_IN_FLOATING;
	
	GPIO_InitStructure.GPIO_Pin		=	GPIO_Pin_6|GPIO_Pin_7;	
	GPIO_Init(GPIOB, &GPIO_InitStructure);
	
	//配置忙信号引脚 BUSY
	GPIO_InitStructure.GPIO_Speed	=	GPIO_Speed_50MHz;
	GPIO_InitStructure.GPIO_Mode 	= 	GPIO_Mode_IN_FLOATING;
	
	GPIO_InitStructure.GPIO_Pin		=	GPIO_Pin_9;	
	GPIO_Init(GPIOB, &GPIO_InitStructure);
	
	/* 起始停止全部ADC设备的转换和输出 */
//	AD7606_CV_H;
//	for(i = 0; i < ADCNum; i++)
//	{
//		CS_H(i);
//	}	
}

//*	函 数 名: SENSORCTRL_GPIOInit
//*	功能说明: 初始化传感器电源GPIO A [0,1,2,3,4,5]
//*	形    参: 无
//*	返 回 值: 无
void SENSORCTRL_GPIOInit(void)
{
	GPIO_InitTypeDef GPIO_InitStruct;
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
	
	GPIO_InitStruct.GPIO_Pin = GPIO_Pin_0 | GPIO_Pin_1 |GPIO_Pin_2 | GPIO_Pin_3 | GPIO_Pin_4 |GPIO_Pin_5;
	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_Out_PP;
	GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
	
	GPIO_Init(GPIOA, &GPIO_InitStruct);
}

//*	函 数 名: AD7606_SetRange
//*	功能说明: 选择AD7606的测量范围
//*	形    参: u8 Range	[1：正负10V；0：正负5V]
//*	返 回 值: 无
void AD7606_SetRange(u8 Range)
{
	if(Range == 1)
	{
		AD7606_Range_10;
	}
	else
	{
		AD7606_Range_5;
	}
}

//*	函 数 名: AD7606_SetOverSample
//*	功能说明: 选择AD7606的过采样率
//*	形    参: u8 OverSample		取值范围[0,6]
//*	返 回 值: 无
void AD7606_SetOverSample(u8 OverSample)
{
	switch(OverSample)
	{
		case 0:					// 000->NO OS
			GPIO_ResetBits(GPIOB, GPIO_Pin_0);//OS2
			GPIO_ResetBits(GPIOA, GPIO_Pin_12);//OS1
			GPIO_ResetBits(GPIOA, GPIO_Pin_11);//OS0
			break;
		case 1:					// 001->2
			GPIO_ResetBits(GPIOB, GPIO_Pin_0);//OS2
			GPIO_ResetBits(GPIOA, GPIO_Pin_12);//OS1
			GPIO_SetBits(GPIOA, GPIO_Pin_11);//OS0
			break;
		case 2:					// 010->4
			GPIO_ResetBits(GPIOB, GPIO_Pin_0);//OS2
			GPIO_SetBits(GPIOA, GPIO_Pin_12);//OS1
			GPIO_ResetBits(GPIOA, GPIO_Pin_11);//OS0
			break;
		case 3:					// 011->8
			GPIO_ResetBits(GPIOB, GPIO_Pin_0);//OS2
			GPIO_SetBits(GPIOA, GPIO_Pin_12);//OS1
			GPIO_SetBits(GPIOA, GPIO_Pin_11);//OS0
			break;
		case 4:					// 100->16
			GPIO_SetBits(GPIOB, GPIO_Pin_0);//OS2
			GPIO_ResetBits(GPIOA, GPIO_Pin_12);//OS1
			GPIO_ResetBits(GPIOA, GPIO_Pin_11);//OS0
			break;
		case 5:					// 101->32
			GPIO_SetBits(GPIOB, GPIO_Pin_0);//OS2
			GPIO_ResetBits(GPIOA, GPIO_Pin_12);//OS1
			GPIO_SetBits(GPIOA, GPIO_Pin_11);//OS0
			break;
		case 6:					// 110->64
			GPIO_SetBits(GPIOB, GPIO_Pin_0);//OS2
			GPIO_SetBits(GPIOA, GPIO_Pin_12);//OS1
			GPIO_ResetBits(GPIOA, GPIO_Pin_11);//OS0
			break;
		default:
			break;
	}
}


//*	函 数 名: AD7606_Reset
//*	功能说明: 复位ADC
//*	形    参: 无
//*	返 回 值: 无
void AD7606_Reset(void) 
{ 
	GPIO_ResetBits(GPIOA,GPIO_Pin_8);
	delay_us(1);
	GPIO_SetBits(GPIOA,GPIO_Pin_8);
	delay_us(1);
	GPIO_ResetBits(GPIOA,GPIO_Pin_8);
}  

//*	函 数 名: AD7606_DeviceSample
//*	功能说明: 选择AD7606设备采样，通过DoutA接收所有数据
//*	形    参: u16 SampleData[8]
//*	返 回 值: 无
void AD7606_DeviceSample(u16 SampleData[8])
{
	int i = 0;
	int j = 0;
//	u16 read_A 	= 0;
//	u16 read_B 	= 0;
	u16 DB_data = 0;
//	u16 mask	= 0x8000;
	
	AD7606_CV_L;										// 触发一次采样
	AD7606_CV_H;
	
	while(GPIO_ReadInputDataBit(GPIO_BUSY, GPIO_Pin_9) 	== Bit_SET);// 等待转换完成
	
	for(i=0;i<8;i++)  
	{
		DB_data = 0;
        AD7606_CS_L; 
	    delay_us(1);	
		for(j=0;j<16;j++)
		{		
			AD7606_SCLK_L;
			delay_us(1);			
			DB_data = ((u16)(GPIO_ReadInputDataBit(GPIOB,GPIO_Pin_6))<< (15-j)) + DB_data ;
			AD7606_SCLK_H;
			delay_us(1);				
		}		
        AD7606_CS_H;
		SampleData[i] = (u16)DB_data;
	}	
}

////*	函 数 名: AD7606_AllDeviceSample_AB
////*	功能说明: 所有AD7606设备的所有通道同时采样，通过DoutA和DoutB接收所有数据
////*	形    参: u16 SampleData[8*ADCNum]
////*	返 回 值: 无
//void AD7606_AllDeviceSample_AB(u16 SampleData[8*ADCNum])
//{
//	int i = 0;
//	int j = 0;
//	int k = 0;
//	u16 read_A 	= 0;
//	u16 read_B 	= 0;
//	u16 mask	= 0x8000;
//	
//	AD7606_CV_L;										// 触发一次采样
//	AD7606_CV_H;
//	
//	for(i = 0; i < ADCNum; i++)
//	{
////		if(i == 6)
////		{
////			while(IS_BUSY_HIGH(11));						// 等待转换完成
////		}
////		else
////		{
////			while(IS_BUSY_HIGH(i));							// 等待转换完成
////		}
//		
//		while(IS_BUSY_HIGH(i));							// 等待转换完成		
//		
//		CS_L(i);
//		for(j = 0; j < 4; j++)
//		{
//			read_A 	= 0;
//			read_B 	= 0;
//			mask 	= 0x8000;
//			for(k = 0; k < 16; k++)
//			{
//				AD7606_SCLK_L;
//				if(IS_DoutA_HIGH)
//				{
//					read_A |= mask;
//				}
//				if(IS_DoutB_HIGH)
//				{
//					read_B |= mask;
//				}
//				
//				AD7606_SCLK_H;
//				mask >>= 1;
//			}			
//			SampleData[8*i+j] = read_A;
//			SampleData[8*i+j+4] = read_B;
//		}
//		CS_H(i);
//	}
//}
//	

//*	函 数 名: AD7606_AllDeviceSample_AB
//*	功能说明: 所有AD7606设备的所有通道同时采样，通过DoutA和DoutB接收所有数据
//*	形    参: u16 SampleData[8*ADCNum]
//*	返 回 值: 无
//void AD7606_AllDeviceSample_AB(u16 SampleData[8*ADCNum])
//{
//	int i = 0;
//	int j = 0;
//	int k = 0;
//	u16 read_A 	= 0;
//	u16 read_B 	= 0;
//	u16 mask	= 0x8000;
//	
//	AD7606_CV_L;										// 触发一次采样
//	AD7606_CV_H;
//	
//	for(i = 0; i < ADCNum; i++)
//	{
////		if(i == 6)
////		{
////			while(IS_BUSY_HIGH(11));						// 等待转换完成
////		}
////		else
////		{
////			while(IS_BUSY_HIGH(i));							// 等待转换完成
////		}
//		
//		while(IS_BUSY_HIGH(i));							// 等待转换完成		
//		
//		CS_L(i);
//		for(j = 0; j < 4; j++)
//		{
//			read_A 	= 0;
//			read_B 	= 0;
//			mask 	= 0x8000;
//			for(k = 0; k < 16; k++)
//			{
//				AD7606_SCLK_L;
//				if(IS_DoutA_HIGH)
//				{
//					read_A |= mask;
//				}
//				if(IS_DoutB_HIGH)
//				{
//					read_B |= mask;
//				}
//				
//				AD7606_SCLK_H;
//				mask >>= 1;
//			}			
//			SampleData[8*i+j] = read_A;
//			SampleData[8*i+j+4] = read_B;
//		}
//		CS_H(i);
//	}
//}



//*	函 数 名: AD7606_DeviceSample_AB
//*	功能说明: 选择AD7606设备采样，通过DoutA和DoutB接收所有数据
//*	形    参: u16 SampleData[8*ADCNum]
//*	返 回 值: 无
void AD7606_DeviceSample_AB(u16 SampleData[8])
{
	int i = 0;
	int j = 0;
	u16 read_A 	= 0;
	u16 read_B 	= 0;
	u16 mask	= 0x8000;
	
	AD7606_CV_L;										// 触发一次采样
	AD7606_CV_L;	
	AD7606_CV_L;		
	AD7606_CV_H;
	
	while(GPIO_ReadInputDataBit(GPIO_BUSY, GPIO_Pin_9) 	== Bit_SET);						// 等待转换完成
	AD7606_CS_L; 

	
	for(i = 0; i < 4; i++)
	{
			    delay_us(10);	
		read_A 	= 0;
		read_B 	= 0;
		mask 	= 0x8000;
//		delay_us(1);	
		for(j = 0; j < 16; j++)
		{
			AD7606_SCLK_L;

			if(IS_DoutA_HIGH)
			{
				read_A |= mask;
			}

			if(IS_DoutB_HIGH)
			{
				read_B |= mask;
			}

//			if(i==3)
//			{
//				USART_SendData(USART1, IS_DoutB_HIGH);  			
//				while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
//			}
						    delay_us(10);	
			AD7606_SCLK_H;
			mask >>= 1;
		}
		SampleData[i] 	= read_A;
		SampleData[i+4] = read_B;
	}
	AD7606_CS_H; 
}

//*	函 数 名: AD7606_DataGet
//*	功能说明: 把AD7606采样的数据保存
//*	形    参: 无
//*	返 回 值: 无
void AD7606_DataGet(void)
{
	u8 i,j;
//	AD7606_DeviceSample(SampleData);
	for(i = 0; i < 6; i++)
  {
			GPIO_SetBits(GPIOA, P[i]); 		       //打开对应传感器组的VCC
			delay_us(200);                         //等待电压稳定 原本是100us
			for(j = 0; j < 4; j++)	
			{
					AD7606_DeviceSample_AB(SampleData);
//				AD7606_DeviceSample(SampleData);
					ADCdata[i][j] = SampleData[7];   //读取对应传感器数值
					delay_us(20);
			}
			GPIO_ResetBits(GPIOA, P[i]);           //关闭对应传感器组的VCC
			AD7606_Reset();
			delay_us(300);
	 }
}

