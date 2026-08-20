#include "PIDab.h"
#include "delay.h"
#include "LED.h"
#include "stm32f10x_it.h"
#include "AD7606.h"
#include <math.h>
#include <string.h>
#include <stdio.h>
#include <stdarg.h>
#include "UsartDma.h" 
// ********** 主函数 **********//

u8 tim_num_MAIN = 0;
u16 cur_hall_data[24] = {100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120,121,122,123};//测试霍尔值
float test_num[24];
u16 haller_temp = 0,num=0;
u8 high8 = 0, low8 = 0;
u8 i,j;
int stop_count[5][4];
static int time=0;	
float x,y;
u16 test=0x7FFF;	

int main()
{
	
//********初始化设置
// I2C总线挂接两个PCA9685
	I2C_INIT(GPIOA, RCC_APB2Periph_GPIOA);		// I2C初始化
//		I2C_SCL_H;
//	I2C_SDA_H;
//	PrescaleConfig_PCA9685(PCA9685_Addr_1, Prescale_Calculate(100));	// 第一块PCA9685初始化，PWM刷新频率800HZ
//	PrescaleConfig_PCA9685(PCA9685_Addr_2, Prescale_Calculate(100));	// 第二块PCA9685初始化，PWM刷新频率800HZ
//	PrescaleConfig_PCA9685(PCA9685_Addr_3, Prescale_Calculate(100));	// 第二块PCA9685初始化，PWM刷新频率800HZ

  AD7606_GPIO_Init();             //	初始化ADC采集模块ad7606
  AD7606_SetRange(1);             //	设置采样范围10V
	AD7606_SetOverSample(4);        //	设置过采样率0
	
//	SENSORCTRL_GPIOInit();			// 传感器电源控制GPIO D [0,1,2,3,4,5]
	Usart_Dma_Init();				// 串口与DMA初始化，发送和接收数据，波特率115200
	delay_ms(200);					// 等待200ms，系统稳定后进行第一次数据采样，将第一次的采样数据作为初始位置
//	PositionInit();					// 确定初始位置
  ab_PID_init();					// 初始化PID参数
  NVIC_Configuration();   // 开启定时器中断
  Timer_Init();
//	setPWM(PCA9685_Addr_1, 15, 4000); 

    
    while(1)
	{	


	}
}


void TIM2_IRQHandler(void)
{
	if (TIM_GetITStatus(TIM2, TIM_IT_Update) == SET)
	{
//		time ++;
		TIM_ClearITPendingBit(TIM2, TIM_IT_Update);
	}
} 


void TIM3_IRQHandler (void)
{

	if (TIM_GetITStatus(TIM3, TIM_IT_Update) != RESET) //检查 TIM3 更新中断发生与否
	{
		TIM_ClearITPendingBit(TIM3, TIM_IT_Update ); //清除 TIM3 更新中断标志
//  	 ReceiveDATAProcessing();	// 检查串口的接收数据
		AD7606_DeviceSample_AB(SampleData);

		time ++;
		printf("%.2f %.2f\r\n",0.01*time,1000*10.0*((int16_t)SampleData[6])/32768);//AD7606电压转化为mv输出


				
	}
	
}




//config NVIC
void NVIC_Configuration(void)
{

	TIM_TimeBaseInitTypeDef TIM_TimeBaseInitStructure; //声明一个结构体变量，用来初始化 GPIO
	NVIC_InitTypeDef NVIC_InitStructure;
	/* 开启定时器 3 时钟 */
	RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM3,ENABLE);
	TIM_ClearITPendingBit(TIM3,TIM_IT_Update);//清除 TIMx 的中断待处理位:TIM 中断源
	TIM_TimeBaseInitStructure.TIM_Period = 200-1;//设置自动重装载寄存器周期的值,计时器时间为500μs
	TIM_TimeBaseInitStructure.TIM_Prescaler = 3600-1;//设置用来作为 TIMx时钟频率预分频值，100Khz 计数频率
	TIM_TimeBaseInitStructure.TIM_ClockDivision = 0; //设置时钟分割:TDTS = Tck_tim
	TIM_TimeBaseInitStructure.TIM_CounterMode =TIM_CounterMode_Up;//TIM 向上计数模式
	TIM_TimeBaseInit(TIM3,&TIM_TimeBaseInitStructure);
	TIM_Cmd(TIM3,ENABLE); //使能或者失能 TIMx 外设
	/* 设置中断参数，并打开中断 */
	TIM_ITConfig(TIM3, TIM_IT_Update, ENABLE ); //使能或者失能指定的TIM 中断
	/* 设置 NVIC 参数 */
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);
	NVIC_InitStructure.NVIC_IRQChannel=TIM3_IRQn; //打开 TIM3_IRQn 的全局中断
	NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority=0;//抢占优先级为 0
	NVIC_InitStructure.NVIC_IRQChannelSubPriority=1; //响应优先级为 1
	NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE; //使能
	NVIC_Init(&NVIC_InitStructure);
}

