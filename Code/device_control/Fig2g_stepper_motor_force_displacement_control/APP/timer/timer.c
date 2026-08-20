//#include "timer.h"
//#include "stm32f10x.h"
// 
// 
// /****************************************************
// * ???:GPIO_Config
// * ??  :?
// * ??  :? 
// * ??  :?
// * ??  :???
// * ???:?
//******************************************************/
////void GPIO_Config(void)
////{ 
////		GPIO_InitTypeDef GPIO_InitStructure; 
//// 
////		RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA , ENABLE); 											//??GPIOA
////		RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM2 | RCC_APB1Periph_TIM3, ENABLE);  //??TIM2,TIM3???
//// 
////    /* Timer2 Channel 1, PA0 */ 
////    GPIO_InitStructure.GPIO_Pin =  GPIO_Pin_0; 
////    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP; 														//????
////    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz; 
////    GPIO_Init(GPIOA, &GPIO_InitStructure);
////	 
////		GPIO_InitStructure.GPIO_Pin = GPIO_Pin_1|GPIO_Pin_2; 												//???????????(GPIOA1)???(GPIOA2)
////		GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;        										//????????
////		GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;       									  //??GPIO???????????50MHZ
////		GPIO_Init(GPIOA, &GPIO_InitStructure);                 										  
////	
////	  GPIO_ResetBits(GPIOA, GPIO_Pin_1);																					//?????????,?????,??
////		GPIO_ResetBits(GPIOA, GPIO_Pin_2);																					//?????????,?????	??	
////	
////}
// 
// 
////================================================================================
// /****************************************************
// * ???:TIM2_Master__TIM3_Slave_Configuration
// * ??  :???????
// * ??  :????speed,??angle 
// * ??  :?
// * ??  :???
// * ???:?
//******************************************************/
//void TIM2_Master__TIM3_Slave_Configuration(u32 PulseFrequency, u32 pulse) 
//{
//	TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure; 
//	TIM_OCInitTypeDef TIM_OCInitStructure; 
//	NVIC_InitTypeDef NVIC_InitStructure; 
//	
//	u16 nPDTemp ; 
//	u16 pulse_number;
//	float p=PulseFrequency;
//	TIM_Cmd(TIM2, DISABLE); 
//	nPDTemp = (11.25/p); 			   																	//TIM2????11.25?1s???(??32???)   ????
//	pulse_number = (17.7778*pulse);																//TIM3????17.7778??1°(??32???)?TIM_Period????0xFFFF   ??????
//	
//	// ????:??PWM?????——TIM2 
//	/* Time base configuration */ 
//	TIM_TimeBaseStructure.TIM_Period = nPDTemp; 									//?????nPDTemp
//	TIM_TimeBaseStructure.TIM_Prescaler = 999; 										//????1000,?f=72khz
//	TIM_TimeBaseStructure.TIM_ClockDivision = 0; 									//??????,??????????,???????
//	TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up; 	//??????
//	TIM_TimeBaseStructure.TIM_RepetitionCounter = 0; 							//????????
//	TIM_TimeBaseInit(TIM2, &TIM_TimeBaseStructure); 
//	
//	// ????:??PWM?????——TIM2 
//	/* PWM1 Mode configuration: Channel1 */    
//	TIM_OCInitStructure.TIM_OCMode = TIM_OCMode_PWM1;				 			  //TIM ???????? 1
//	TIM_OCInitStructure.TIM_OCPolarity = TIM_OCPolarity_High; 			//?????
//	TIM_OCInitStructure.TIM_OutputState = TIM_OutputState_Enable; 	//????
//	TIM_OCInitStructure.TIM_Pulse = nPDTemp>>1;											//50% //??tim_ccr??,????????
//	TIM_OC1Init(TIM2, &TIM_OCInitStructure); 												//???
//	TIM_OC1PreloadConfig(TIM2, TIM_OCPreload_Enable); 							//?? TIMx ? CCR1 ????????
//	TIM_ARRPreloadConfig(TIM2, ENABLE); 														//?????? TIMx ? ARR ????????
// 
//	
//	// ????:?????????——TIM3 
//	TIM_TimeBaseStructure.TIM_Period = pulse_number;      							//0x1900?360°;//??????????		     
//	TIM_TimeBaseStructure.TIM_Prescaler = 0; 
//	TIM_TimeBaseStructure.TIM_ClockDivision = 0; 
//	TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up; 
//	TIM_TimeBaseStructure.TIM_RepetitionCounter = 0; 
//	TIM_TimeBaseInit(TIM3, &TIM_TimeBaseStructure); 
//	
//	
//	// ????:??????????????——TIM3
//	// Output Compare Active Mode configuration: Channel1 
//	TIM_OCInitStructure.TIM_OCMode = TIM_OCMode_Inactive; 							//?????????,(??????????????,???????/?????????,????????)      
//	TIM_OCInitStructure.TIM_OCPolarity = TIM_OCPolarity_High; 
//	TIM_OCInitStructure.TIM_OutputState = TIM_OutputState_Enable; 
//	TIM_OCInitStructure.TIM_Pulse = 0xFFFF;														 // ??????????   
//	TIM_OC1Init(TIM3, &TIM_OCInitStructure); 
//	
// 
//	// ??TIM2????? 
//	// Select the Master Slave Mode 
//	TIM_SelectMasterSlaveMode(TIM2, TIM_MasterSlaveMode_Enable);	 //?? TIM2 ?/??????
//	// Master Mode selection  
//	TIM_SelectOutputTrigger(TIM2, TIM_TRGOSource_Update); 				//????????????
//	
//	
//	// ??TIM3????? 
//	// Slave Mode selection: TIM3 
//	TIM_SelectSlaveMode(TIM3, TIM_SlaveMode_Gated); 					//?? TIM3????   TIM_SlaveMode_Gated-?????(TRGI)????????????
//	TIM_SelectInputTrigger(TIM3, TIM_TS_ITR1); 								//?? TIM3 ?????    TIM_TS_ITR1-TIM ???? 1
//	TIM_ITRxExternalClockConfig(TIM3, TIM_TS_ITR1);						//?? TIM3 ???????????   TIM_TS_ITR1-TIM ???? 1
//	TIM_ITConfig(TIM3, TIM_IT_CC1, ENABLE); 									//??TIM3     TIM ??/?? 1 ??? 	 
//	
//	
//	NVIC_InitStructure.NVIC_IRQChannel = TIM3_IRQn;				
//	NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 0;
//	NVIC_InitStructure.NVIC_IRQChannelSubPriority = 0;
//	NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
//	NVIC_Init(&NVIC_InitStructure);
//	
//	
//	TIM_Cmd(TIM2, ENABLE); 
//	TIM_Cmd(TIM3, ENABLE); 
//} 
// 
// /****************************************************
// * ???:Frequence_Setting
// * ??  :?
// * ??  :? 
// * ??  :?
// * ??  :???
// * ???:?
//******************************************************/
//void Frequence_Setting(u32 PulseFrequency) 
//{
//	u16 nPDTemp ; 
// 
//	TIM_Cmd(TIM2, DISABLE);                       //??????
//	nPDTemp = 72000UL/PulseFrequency;             //?????
// 
//	TIM_SetAutoreload(TIM2,nPDTemp);
//	TIM_GenerateEvent(TIM2,TIM_EventSource_Update);
//	TIM_SetCompare1(TIM2,nPDTemp/2);
//}
// 
// /****************************************************
// * ???:Output_Pulse
// * ??  :?
// * ??  :? 
// * ??  :?
// * ???:?
//******************************************************/
//void Output_Pulse(u16 Num)
//{
//		GPIO_ResetBits(GPIOA, GPIO_Pin_2);				//?????????,??
//		TIM3->CCR1 = Num;                					//???????????????
//		TIM3->CNT = 0; 														//??????????
//		TIM_Cmd(TIM3, ENABLE); 										//??????
//		TIM_ITConfig(TIM3, TIM_IT_CC1, ENABLE);   //?????????
//		TIM_Cmd(TIM2, ENABLE);                    //??????
//}
// 
// /****************************************************
// * ???:angle_set
// * ??  :?
// * ??  :? 
// * ??  :?
// * ???:?
//******************************************************/
//void angle_set(u8 dir,u8 angle)
//{
//	if(dir==0)
//				GPIO_ResetBits(GPIOA, GPIO_Pin_1);//?????????,??
//	else
//				GPIO_SetBits(GPIOA, GPIO_Pin_1);//?????????,??
//	
//	Output_Pulse(angle*6400);
//}
// 
// 
//void TIM3_IRQHandler(void) 
//{
//	if (TIM_GetITStatus(TIM3, TIM_IT_CC1) != RESET) 	   // TIM_IT_CC1
//	{ 
//		TIM_ClearITPendingBit(TIM3, TIM_IT_CC1); // ??????? 
//		TIM_Cmd(TIM2, DISABLE); // ????? 
//		TIM_Cmd(TIM3, DISABLE); // ????? 
//		TIM_ITConfig(TIM3, TIM_IT_CC1, DISABLE); 
//	
//	} 
//} 