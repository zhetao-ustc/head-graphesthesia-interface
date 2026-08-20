#include "TIM.h"
int HallValueDifference[NumOfSeg][NumOfSMA];
u16 HallValue_now[NumOfSeg][NumOfSMA];
u16 HallValue_past[NumOfSeg][NumOfSMA];

// 初始化函数
void TIM_init(void)
{
	// 计时器初始化
	TIM_TimeBaseInitTypeDef TIM_TimeBaseInitStructure;
	NVIC_InitTypeDef NVIC_InitStructure;
	
	RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM3,ENABLE);							// 挂接在APB1上的基本定时器的时钟频率为72MHz
	
	TIM_ClearITPendingBit(TIM3,TIM_IT_Update);									// 清除中断标志位
	
	TIM_TimeBaseInitStructure.TIM_Period = 10*TicPeriod;								// 确定每个周期的计数次数：计数1000次；计时周期为：100ms
	TIM_TimeBaseInitStructure.TIM_Prescaler = 7199;								// 对APB1时钟进行分频（除数系统自动加1），分频后为每计数一次所需要的时间：10kHz；0.1ms
	TIM_TimeBaseInitStructure.TIM_ClockDivision = 0; 							// 时钟分割，这里不进行时钟分割操作
	TIM_TimeBaseInitStructure.TIM_CounterMode = TIM_CounterMode_Up;				// 向上计数
	TIM_TimeBaseInit(TIM3,&TIM_TimeBaseInitStructure);
	
	TIM_Cmd(TIM3,ENABLE);														// 使能计时器3，最好在所有初始化准备完成后，再使能计时器
	
	TIM_ITConfig(TIM3, TIM_IT_Update, ENABLE); 									// 启动更新触发的计时器3中断
	
	// 计时器中断初始化
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);
	
	NVIC_InitStructure.NVIC_IRQChannel=TIM3_IRQn;
	NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority=0; 
	NVIC_InitStructure.NVIC_IRQChannelSubPriority=1;
	NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE; 
	NVIC_Init(&NVIC_InitStructure);
}

// 差分数据的预处理，在主函数循环前使用
void DifferenceDataPretreat(void)
{
	u8 i,j = 0;
	for(i = 0;i < NumOfSeg;i++)
	{
		for(j = 0;j < NumOfSMA;j++)
		{
			HallValue_past[i][j] = AdcData[i][j];
			HallValue_now[i][j] = AdcData[i][j];
			HallValueDifference[i][j] = HallValue_now[i][j] - HallValue_past[i][j];
		}
	}
}

// 计时器中断函数
void TIM3_IRQHandler(void)
{
	u8 i,j = 0;
	if(TIM_GetITStatus(TIM3, TIM_IT_Update) != RESET)
	{
		TIM_ClearITPendingBit(TIM3,TIM_IT_Update);
		for(i = 0;i < NumOfSeg;i++)
		{
			for(j = 0;j < NumOfSMA;j++)
			{
				HallValue_now[i][j] = AdcData[i][j];
				HallValueDifference[i][j] = HallValue_now[i][j] - HallValue_past[i][j];
				HallValue_past[i][j] = HallValue_now[i][j];
			}
		}
	}
}
