#include "LED.h"

void LED_Init()
{
	GPIO_InitTypeDef GPIO_InitStructure; 
	
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOC,ENABLE);
	
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_All;
	GPIO_InitStructure.GPIO_Mode=GPIO_Mode_Out_PP;
	GPIO_InitStructure.GPIO_Speed=GPIO_Speed_50MHz;
	GPIO_Init(GPIOC,&GPIO_InitStructure); 
}

/**********************************************************
 * 函数名：TIMX_GPIO_Config
 * 描述  ：配置 TIM2 TIM3  TIM4 复用输出PWM时用到的I/O
 * 输入  ：无
 * 输出  ：无
 * 调用  ：内部调用
 ********************************************************/

  	

static void TIMx_GPIO_Config(void) 
{
	//RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1, DISABLE); //关闭PA9串口1功能
	
  GPIO_InitTypeDef GPIO_InitStructure;  
	RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM3, ENABLE);
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOC | RCC_APB2Periph_AFIO, ENABLE);
	//TIM3 CH1-4重映射PC6-9
  GPIO_InitStructure.GPIO_Pin =  GPIO_Pin_15;
  GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;		    // 复用推挽输出
  GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
  GPIO_Init(GPIOC, &GPIO_InitStructure);
	//TIM3 Full remapping pins 
	GPIO_PinRemapConfig(GPIO_FullRemap_TIM3, ENABLE);

}

/**********************************************************
 * 函数名：TIMx_PWM_Init()
 * 描述  ：配置 TIM2 TIM3 TIM4 初始化
 * 输入  ：无
 * 输出  ：无
 * 调用  ：内部调用
 ********************************************************/
 void TIMx_PWM_Init()
{
//  TIMx_GPIO_Config();
  TIMx_Mode_Config();
}	

/**********************************************************
 * 函数名：TIMx_Mode_Config
 * 描述  ：配置 TIM2 TIM3 TIM4 的  PWM 信号模式  周期 极性 占空比
 * 输入  ：无
 * 输出  ：无
 * 调用  ：内部调用
 ********************************************************/
static void TIMx_Mode_Config(void)
{
//	
// TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure;
 TIM_TimeBaseInitTypeDef TIM_TimeBaseInitStructure;

//// TIM_OCInitTypeDef TIM_OCInitStructure;
//// TIM_BDTRInitTypeDef TIM_BDTRInitStructure; 

//// 
// /* Time base configuration */
// 
// TIM_TimeBaseStructure.TIM_Period = 36000;      //当定时器从0计数到14399，即为14400次，为一个定时周期
// TIM_TimeBaseStructure.TIM_Prescaler = 0;      //设置预分频：预分频 100 ，即为720000Hz
////频率 100微秒
// TIM_TimeBaseStructure.TIM_ClockDivision = 0;    //设置时钟分频系数：不分频
// TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up; //向上计数模式


 
// TIM_TimeBaseInit(TIM3, &TIM_TimeBaseStructure);


// TIM_ARRPreloadConfig(TIM3, ENABLE);
// 
// TIM_ClearITPendingBit(TIM3, TIM_IT_CC1); 
// TIM_ITConfig(TIM3,TIM_IT_CC1,ENABLE);
// 
// /* TIM3 enable counter */
// TIM_Cmd(TIM3, ENABLE);                           //使能定时器3
// 
//  
 }

 
 