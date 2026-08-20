#include "UsartAdcDma.h"
u8 UsartData[2+1+4*NumOfSeg*NumOfSMA+1];
signed short Received_data[1+2*NumOfSeg*NumOfSMA];
u16 AdcData[NumOfSeg][NumOfSMA];
u16 AdcDataSum[NumOfSeg][NumOfSMA];
u16 filter_queue[NumOfSeg][NumOfSMA][N];

void Usart_Dma_init(void)
{
	GPIO_InitTypeDef GPIO_InitStruct;	
	USART_InitTypeDef USART_InitStruct;
	DMA_InitTypeDef DMA_InitStruct;
	
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1, ENABLE);
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO, ENABLE);
	RCC_AHBPeriphClockCmd(RCC_AHBPeriph_DMA1, ENABLE); 
	
	GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_InitStruct.GPIO_Pin = GPIO_Pin_9;
	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_AF_PP;
	GPIO_Init(GPIOA, &GPIO_InitStruct);
	
	GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_InitStruct.GPIO_Pin = GPIO_Pin_10;
	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_IN_FLOATING;
	GPIO_Init(GPIOA, &GPIO_InitStruct);	
	
	USART_InitStruct.USART_BaudRate = 115200;
	USART_InitStruct.USART_WordLength = USART_WordLength_8b;
	USART_InitStruct.USART_StopBits = USART_StopBits_1;
	USART_InitStruct.USART_Parity = USART_Parity_No;
	USART_InitStruct.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
	USART_InitStruct.USART_Mode = USART_Mode_Tx | USART_Mode_Rx;
	USART_Init(USART1, &USART_InitStruct);
	
	DMA_DeInit(DMA1_Channel5);
	
	DMA_InitStruct.DMA_PeripheralBaseAddr = (u32)(&USART1->DR);
	DMA_InitStruct.DMA_MemoryBaseAddr = (u32)&UsartData;
	DMA_InitStruct.DMA_DIR = DMA_DIR_PeripheralSRC;
	DMA_InitStruct.DMA_BufferSize = 2+1+4*NumOfSeg*NumOfSMA+1;
	DMA_InitStruct.DMA_PeripheralInc = DMA_PeripheralInc_Disable;
	DMA_InitStruct.DMA_MemoryInc = DMA_MemoryInc_Enable;
	DMA_InitStruct.DMA_PeripheralDataSize = DMA_PeripheralDataSize_Byte;
	DMA_InitStruct.DMA_MemoryDataSize = DMA_MemoryDataSize_Byte;
	DMA_InitStruct.DMA_Mode = DMA_Mode_Circular;
	DMA_InitStruct.DMA_Priority = DMA_Priority_High;
	DMA_InitStruct.DMA_M2M = DMA_M2M_Disable;
	DMA_Init(DMA1_Channel5, &DMA_InitStruct);
	
	DMA_Cmd(DMA1_Channel5, ENABLE);

	USART_DMACmd(USART1, USART_DMAReq_Rx, ENABLE);
			
	USART_Cmd(USART1, ENABLE);
}

void ADC_DMA_init(void)
{
	GPIO_InitTypeDef GPIO_ADC_InitStructure;
	ADC_InitTypeDef ADC_InitStructure;
	DMA_InitTypeDef DMA_InitStructure; 
	
	
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA | RCC_APB2Periph_GPIOB | RCC_APB2Periph_GPIOC | RCC_APB2Periph_AFIO, ENABLE);
	RCC_AHBPeriphClockCmd(RCC_AHBPeriph_DMA1,ENABLE);
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_ADC1,ENABLE);			//ADC时钟
	RCC_ADCCLKConfig(RCC_PCLK2_Div6);							//ADC时钟分频为12MHz,最大14M 设置ADC时钟（ADCCLK）
	
	
	//ADC通道0,1,2,3,4,5,6,7; PA0,1,2,3,4,5,6,7 
	GPIO_ADC_InitStructure.GPIO_Pin = GPIO_Pin_0 | GPIO_Pin_1 | GPIO_Pin_2 | GPIO_Pin_3 | GPIO_Pin_4 | GPIO_Pin_5 | GPIO_Pin_6 | GPIO_Pin_7; 
	GPIO_ADC_InitStructure.GPIO_Mode = GPIO_Mode_AIN;				//模拟输入
	GPIO_ADC_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;	
	GPIO_Init(GPIOA,&GPIO_ADC_InitStructure);
	//ADC通道8,9; PB0,1
	GPIO_ADC_InitStructure.GPIO_Pin = GPIO_Pin_0 | GPIO_Pin_1;     																					
	GPIO_ADC_InitStructure.GPIO_Mode = GPIO_Mode_AIN;				//模拟输入
	GPIO_ADC_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;	
	GPIO_Init(GPIOB,&GPIO_ADC_InitStructure);
	//ADC通道10,11,12,13,14,15; PC0,1,2,3,4,5
	GPIO_ADC_InitStructure.GPIO_Pin = GPIO_Pin_0 | GPIO_Pin_1 | GPIO_Pin_2 | GPIO_Pin_3 | GPIO_Pin_4 | GPIO_Pin_5;     
	GPIO_ADC_InitStructure.GPIO_Mode = GPIO_Mode_AIN;				//模拟输入
	GPIO_ADC_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;	
	GPIO_Init(GPIOC,&GPIO_ADC_InitStructure);	
	
	
	//***** ADC结构体参数配置，相关功能选择 *****//
	ADC_InitStructure.ADC_Mode = ADC_Mode_Independent; 
	ADC_InitStructure.ADC_ScanConvMode = ENABLE; 
	ADC_InitStructure.ADC_ContinuousConvMode = ENABLE; 
	ADC_InitStructure.ADC_ExternalTrigConv = ADC_ExternalTrigConv_None; 
	ADC_InitStructure.ADC_DataAlign = ADC_DataAlign_Right; 
	ADC_InitStructure.ADC_NbrOfChannel = NumOfSMA*NumOfSeg;
	
	ADC_Init(ADC1, &ADC_InitStructure);
	//*******************************************//
	
	
	// ****** 配置规则组通道 ****** //
	// ****** 设置指定ADC的规则组通道，设置它们的转化顺序和采样时间 ****** //
		ADC_RegularChannelConfig(ADC1, ADC_Channel_0, 4, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_1, 5, ADC_SampleTime_239Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_2, 6, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_3, 1, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_4, 2, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_5, 3, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_6, 7, ADC_SampleTime_239Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_7, 8, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_8, 9, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_9, 10, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_10, 11, ADC_SampleTime_239Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_11, 12, ADC_SampleTime_239Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_12, 13, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_13, 14, ADC_SampleTime_239Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_14, 15, ADC_SampleTime_239Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_15, 16, ADC_SampleTime_239Cycles5);	
	
	
	// ******DMA结构体参数配置****** //
	DMA_DeInit(DMA1_Channel1);										// DMA通道1支持ADC1使用	

	DMA_InitStructure.DMA_PeripheralBaseAddr = (u32)&ADC1->DR;
	DMA_InitStructure.DMA_MemoryBaseAddr = (u32)&AdcData; 
	DMA_InitStructure.DMA_DIR = DMA_DIR_PeripheralSRC;					
	DMA_InitStructure.DMA_BufferSize = NumOfSMA*NumOfSeg;							
	DMA_InitStructure.DMA_PeripheralInc = DMA_PeripheralInc_Disable; 
	DMA_InitStructure.DMA_MemoryInc = DMA_MemoryInc_Enable; 
	DMA_InitStructure.DMA_PeripheralDataSize = DMA_PeripheralDataSize_HalfWord; 
	DMA_InitStructure.DMA_MemoryDataSize = DMA_MemoryDataSize_HalfWord;
	DMA_InitStructure.DMA_Mode = DMA_Mode_Circular; 
	DMA_InitStructure.DMA_Priority = DMA_Priority_High;
	DMA_InitStructure.DMA_M2M = DMA_M2M_Disable; 	
	
	DMA_Init(DMA1_Channel1, &DMA_InitStructure);
	DMA_Cmd(DMA1_Channel1,ENABLE);	
	// ***************************** //
	
	ADC_DMACmd(ADC1, ENABLE); 								//启动DMA
	ADC_Cmd(ADC1,ENABLE);									//ADC使能

	ADC_ResetCalibration(ADC1);								//重置指定的ADC的校准寄存器
	while(ADC_GetResetCalibrationStatus(ADC1));				//获取ADC重置校准寄存器的状态
	
	ADC_StartCalibration(ADC1);								//开始指定ADC的校准状态
	while(ADC_GetCalibrationStatus(ADC1));					//获取指定ADC的校准程序
	
	ADC_SoftwareStartConvCmd(ADC1, ENABLE);
}


void UsartDataProcess(void)																// 整合串口接收到的数据
{
	u8 i = 0;
	if(UsartData[2+1+4*NumOfSeg*NumOfSMA] == 4*NumOfSeg*NumOfSMA)
	{
		if(UsartData[0] == 0xaa)
		{
			if(UsartData[1] == 0xaa)
			{
				Received_data[0] = UsartData[2];
				for(i = 1; i <= 2*NumOfSeg*NumOfSMA; i++)
				{
					Received_data[i] = (UsartData[2*i+1] << 8) + UsartData[2*i+2];			// 合并数据
				}			
			}

			UsartData[1] = 0;			
		}
		UsartData[0] = 0;
	}
	UsartData[2+1+4*NumOfSeg*NumOfSMA] = 0;
}

void Usart_Send16bitData(u16 data)
{
	u8 data_seperated[] = {0, 0};
	u8 i = 0;
	
	data_seperated[0] = (data >> 8) & 0xff;
	data_seperated[1] = data & 0xff;
	
	for(i = 0;i < 2;i++)
	{
		USART_SendData(USART1,data_seperated[i]);  			
		while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	}
}

void AdcDataPreprocess(void)
{
	u8 i,j,k = 0;
	for(i = 0; i < NumOfSeg; i++)
	{
		for(j = 0; j < NumOfSMA; j++)
		{			
			AdcDataSum[i][j] = 0;
			for(k = 0; k < N; k++)
			{
				filter_queue[i][j][k]= AdcData[i][j];
				AdcDataSum[i][j] = AdcDataSum[i][j] + filter_queue[i][j][k];
			}
		} 
	}
}

void AdcDataProcess(void)
{
	u8 i,j = 0;
	int k = 0;
	for(i = 0; i < NumOfSeg; i++)																				// 判断关节数
	{
		for(j = 0; j < NumOfSMA; j++)																			// 判断SMA序号
		{
			for(k = N-1; k >= 0; k--)																			// 队列从后向前循环
			{
				if(k == N-1)
				{
					AdcDataSum[i][j] = AdcDataSum[i][j] - filter_queue[i][j][k];								// 末尾出列，从总和中扣除
				}
				if(k > 0)
				{
					filter_queue[i][j][k] = filter_queue[i][j][k-1];											// 队列数据向后顺移一位，末尾出列		
				}
				if(k == 0)
				{
					filter_queue[i][j][k] = AdcData[i][j];														// 队首入列
					AdcDataSum[i][j] = AdcDataSum[i][j] + filter_queue[i][j][k];								// 队首入列，新入列数据加入总和
				}
			}
		}
	}	
}
