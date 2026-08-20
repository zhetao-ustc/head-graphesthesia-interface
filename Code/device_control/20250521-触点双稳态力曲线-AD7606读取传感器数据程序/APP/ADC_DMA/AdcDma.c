#include "AdcDma.h"
vu16 AD_Value[M];
vu32 sum[M];
vu16 queue[M][N];
void ADC_DMA_init()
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
	ADC_InitStructure.ADC_NbrOfChannel = M;
	
	ADC_Init(ADC1, &ADC_InitStructure);
	//*******************************************//
	
	
	// ****** 配置规则组通道 ****** //
	// ****** 设置指定ADC的规则组通道，设置它们的转化顺序和采样时间 ****** //
		ADC_RegularChannelConfig(ADC1, ADC_Channel_0, 1, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_1, 2, ADC_SampleTime_1Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_2, 3, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_3, 4, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_4, 5, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_5, 6, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_6, 7, ADC_SampleTime_1Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_7, 8, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_8, 9, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_9, 10, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_10, 11, ADC_SampleTime_1Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_11, 12, ADC_SampleTime_1Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_12, 13, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_13, 14, ADC_SampleTime_1Cycles5);
		ADC_RegularChannelConfig(ADC1, ADC_Channel_14, 15, ADC_SampleTime_1Cycles5);	
		ADC_RegularChannelConfig(ADC1, ADC_Channel_15, 16, ADC_SampleTime_1Cycles5);	
	
	
	// ******DMA结构体参数配置****** //
	DMA_DeInit(DMA1_Channel1);										// DMA通道1支持ADC1使用	

	DMA_InitStructure.DMA_PeripheralBaseAddr = (u32)&ADC1->DR;
	DMA_InitStructure.DMA_MemoryBaseAddr = (u32)&AD_Value; 
	DMA_InitStructure.DMA_DIR = DMA_DIR_PeripheralSRC;					
	DMA_InitStructure.DMA_BufferSize = M;							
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



void before_filter(void)
{
	u8 i = 0;
	u8 j = 0;
	for(i = 0; i < M; i++)
	{
		sum[i] = 0;
		for(j = 0; j < N; j++)
		{
			queue[i][j] = AD_Value[i];
		}
		for(j = 0; j < N; j++)
		{
			sum[i] = sum[i] + queue[i][j];
		}
	}
}
	

void Data_filter(void)
{
	u8 i = 0;
	int j = 0;
						
	for(i = 0; i < M; i++)												// 对每个对应通道的队列进行操作	
	{
		for(j = N-1; j >= 0; j--)											// 对每个10位队列进行操作			
		{
			if(j == N-1)
			{
				sum[i] = sum[i] - queue[i][j];							// 末尾出列，从总和中扣除
			}
			if(j > 0)										
			{
				queue[i][j] = queue[i][j-1];							// 队列数据向后顺移一位，末尾出列		
			}
			if(j == 0)										
			{
				queue[i][j] = AD_Value[i];								// 队首入列
				sum[i] = sum[i] + queue[i][j];							// 队首入列，新入列数据加入总和
			}
		}
	}
}

