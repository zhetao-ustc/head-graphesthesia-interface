#include "TLC1543.h"
//u16 P[6]= {GPIO_Pin_0, GPIO_Pin_1, GPIO_Pin_2, GPIO_Pin_3, GPIO_Pin_4, GPIO_Pin_5};
//u16 ADCdata[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];
float POSMeasure[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];		// 每个传感器测量得到的标定位置
u16 POSInitVolt[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];		// 初始霍尔数字量
float POSInit[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];		// 初始位置
float stress[GROUPOFSENSOR*NUMOFSEG];					// 压缩量
float DPM[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];			// 每个传感器测量得到的位移量
float interpDatax[LEN] = {990,969,951,933,913,897,880,867,839,814,789,771,754,738,723,710,698,681,667,654,642,632,620,609,596,586,579,572,567,561,555,551,547,544,541,538,536};
float interpDatay[LEN] = {0,0.05,0.1,0.15,0.2,0.25,0.3,0.35,0.45,0.55,0.65,0.75,0.85,0.95,1.05,1.15,1.25,1.4,1.55,1.7,1.85,2,2.2,2.4,2.7,3,3.3,3.6,3.9,4.3,4.8,5.4,6.1,6.8,7.7,9.1,11};

// TLC1543硬件初始化,PB1-PB4
void TLC1543_GPIOInit(void)
{
	GPIO_InitTypeDef GPIO_InitStruct;
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB,ENABLE);

	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_Out_PP;
	GPIO_InitStruct.GPIO_Pin = IOCLK|ADDR|CS;	
	GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_Init(GPIOB,&GPIO_InitStruct);

	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_IPU;
	GPIO_InitStruct.GPIO_Pin = DOUT|EOC;	
	GPIO_Init(GPIOB,&GPIO_InitStruct);
}
// 传感器电源控制GPIO A [0,1,2,3,4,5]
//void SENSORCTRL_GPIOInit(void)
//{
//	GPIO_InitTypeDef GPIO_InitStruct;
//	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
//	
//	GPIO_InitStruct.GPIO_Pin = GPIO_Pin_0 | GPIO_Pin_1 |GPIO_Pin_2 | GPIO_Pin_3 | GPIO_Pin_4 |GPIO_Pin_5;
//	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_Out_PP;
//	GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
//	
//	GPIO_Init(GPIOA, &GPIO_InitStruct);
//}
// 采样函数	
u16 TLC1543_sampleData(u8 Channel)
{
	unsigned int ConvertValue;
	unsigned char i, Chan;
	unsigned char ConvertValueL, ConvertValueH;
	unsigned char delay;
 
 	ConvertValueL = ConvertValueH = 0; 
 	delay = 0;
	if(GPIO_ReadInputDataBit(GPIOB, EOC))
	{
		GPIO_ResetBits(GPIOB, IOCLK);
		
		GPIO_SetBits(GPIOB, CS);
		delay_us(1);//Wait2us;
		GPIO_ResetBits(GPIOB, CS);
		delay_us(1);//Wait2us;
		
		Channel = Channel << 4;
		
		for (i = 0; i < 4; i ++) 				//第一个10位时钟周期的前4位用来发送通道地址
		{
			Chan = Channel;
			Chan = Chan >> 7;
			if(Chan)
				GPIO_SetBits(GPIOB, ADDR);
			else
				GPIO_ResetBits(GPIOB, ADDR);
			delay_us(2);//Wait2us;
			
			GPIO_SetBits(GPIOB, IOCLK);
			GPIO_ResetBits(GPIOB, IOCLK);
			Channel = Channel << 1;
		}	
		for (i = 0; i < 6;i ++)					//第一个10位时钟周期的后6位无信息 
		{
			GPIO_SetBits(GPIOB, IOCLK);
			GPIO_ResetBits(GPIOB, IOCLK);
		}
		
		
		GPIO_SetBits(GPIOB, CS);

		
		while ((!GPIO_ReadInputDataBit(GPIOB, EOC)) && (delay < 10))	//跳过转化时间，防止信号出错
		{
			delay_us(10);//Wait10us;
			delay ++;
		}
		if (delay == 10)
		{
			return (0xFFFF);
		}
		else
		{										//开始第二个10位时钟周期，用来读取相应通道的转化值
			delay_us(10);//Wait10us;
			GPIO_ResetBits(GPIOB, IOCLK);
			
			GPIO_SetBits(GPIOB, CS);
			delay_us(1);//Wait1us;
			GPIO_ResetBits(GPIOB, CS);
			delay_us(1);//Wait1us;
			
			for (i = 0; i < 2; i ++) 
			{
				GPIO_SetBits(GPIOB, IOCLK);
				ConvertValueH <<= 1;
				if(GPIO_ReadInputDataBit(GPIOB, DOUT))
					ConvertValueH |= 0x1;
				GPIO_ResetBits(GPIOB, IOCLK);
				delay_us(1);//Wait1us;
			} 
			for (i = 0; i < 8; i ++) 
			{
				GPIO_SetBits(GPIOB, IOCLK);
				ConvertValueL <<= 1;
				if(GPIO_ReadInputDataBit(GPIOB, DOUT))
					ConvertValueL |= 0x1;
				GPIO_ResetBits(GPIOB, IOCLK);
				delay_us(1);//Wait1us;
			} 
			
			GPIO_SetBits(GPIOB, CS);
			ConvertValue = ConvertValueH;
			ConvertValue <<= 8;
			ConvertValue |= ConvertValueL;
			return ConvertValue; 
		}
	}
}
// 分段插值函数（没有考虑超出两端的情况）
float pwlineInterp(float xa[], float ya[], int length, float data, int flag)
{
	int low		= 0;
	int high	= length - 1;
	int mid;
	
	if(flag == 0)			// flag == 0时，data为x，分段插值得到y
	{
		while(high - low == 1)
		{
			mid = (high + low)/2;
			if(xa[mid] < data)
				low = mid;
			else if(xa[mid] > data)
				high = mid;
			else
				return ya[mid];
		}
		return ya[low]*(data - xa[high])/(xa[low] - xa[high]) + ya[high]*(data - xa[low])/(xa[high] - xa[low]);
	}
	else					// flag != 0时，data为y，分段插值得到x
	{
		while(high - low == 1)
		{
			mid = (high + low)/2;
			if(ya[mid] < data)
				low = mid;
			else if(ya[mid] > data)
				high = mid;
			else
				return ya[mid];
		}
		return xa[low]*(data - ya[high])/(ya[low] - ya[high]) + xa[high]*(data - ya[low])/(ya[high] - ya[low]);		
	}
}
// 采样数据存储函数
void DataGet(void)
{
	u8 i,j;
	for(i = 0; i < CTRLCHANNAL; i++)
	{
		if(i == 5)
	  {
			GPIO_SetBits(GPIOA, GPIO_Pin_5); 
		}
		GPIO_SetBits(GPIOA, P[i]); 		//打开对应传感器组的VCC
		delay_us(120);      //等待电压稳定 原本是100us
		for(j = 1; j < SCANCHANNAL+1; j++)	
		{
			
			ADCdata[i][j-1] = TLC1543_sampleData(j);  //读取对应传感器数值
			delay_us(15);
			
		}
		GPIO_ResetBits(GPIOA, P[i]);   //关闭对应传感器组的VCC
		if(i == 5)
	  {
			GPIO_ResetBits(GPIOA, GPIO_Pin_5); 
		}
	}
	

	
	  //手腕传感器以及大拇指旋转传感器放在这里读取，后期可以合并
//		ADCdata[5][0] = TLC1543_sampleData(5);  
//		delay_us(15);
//		ADCdata[5][1] = TLC1543_sampleData(6);  
//		delay_us(15);
}
// 位置初始化函数
void PositionInit(void)
{
	u8 i,j;
	for(i = 0; i < GROUPOFSENSOR*NUMOFSEG; i++)
	{
		for(j = 0; j < NUMOFSMA; j++)
		{
			POSInitVolt[i][j] = ADCdata[i][j];
			POSInit[i][j] = POSInitVolt[i][j];
		}
	}
}
// 常曲率模型取均值法数据处理（不包含压缩补偿）
void DATAProcessing_AVG(void)
{
	u8 i,j;
	for(i = 0; i < NUMOFSEG; i++)
	{
		for(j = 0; j < GROUPOFSENSOR; j++)
		{
			POSMeasure[i][j] = ADCdata[i][j];//将ADC内的数值转存到POSMeasure中
			DPM[i][j] = (POSInit[i][j] - POSMeasure[i][j]);		// 测得23个位移量
		}
	}	
}
