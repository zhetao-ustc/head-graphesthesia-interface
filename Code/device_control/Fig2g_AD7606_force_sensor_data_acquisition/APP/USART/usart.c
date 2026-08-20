#include "usart.h"
vu8 usart_datareceive[10];
vu8 interupt_flag = 0;
vu8 data_flag = 0;
void usart232_init()
{
	//***** 首先创建所需要的结构体变量 *****//
	GPIO_InitTypeDef GPIO_USART232_InitStructure;
	USART_InitTypeDef USART_InitStructure;
	NVIC_InitTypeDef NVIC_USART_InitStructure;
	
	
	//***** 配置232通讯引脚结构体 *****//
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
	
	GPIO_USART232_InitStructure.GPIO_Pin = GPIO_Pin_9;
	GPIO_USART232_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_USART232_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
	
	GPIO_Init(GPIOA, &GPIO_USART232_InitStructure);
	
	GPIO_USART232_InitStructure.GPIO_Pin = GPIO_Pin_10;
	GPIO_USART232_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_USART232_InitStructure.GPIO_Mode = GPIO_Mode_IN_FLOATING;
	
	GPIO_Init(GPIOA, &GPIO_USART232_InitStructure);
	//*********************************//
	
	
	//***** 需要开启引脚复用功能时钟 *****//
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO, ENABLE);
	
	
	//***** 配置并初始化usart232结构体，可选串口USART1/2/3 *****//
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1, ENABLE);
	
	USART_InitStructure.USART_BaudRate = 9600;
	USART_InitStructure.USART_WordLength = USART_WordLength_8b;
	USART_InitStructure.USART_StopBits = USART_StopBits_1;
	USART_InitStructure.USART_Parity = USART_Parity_No;
	USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
	USART_InitStructure.USART_Mode = USART_Mode_Tx | USART_Mode_Rx;
	
	USART_Init(USART1, &USART_InitStructure);
	
	USART_Cmd(USART1, ENABLE);						//串口使能
	
	USART_ITConfig(USART1, USART_IT_RXNE, ENABLE);	//使能或失能选定的USART中断，接收中断
	
	USART_ClearFlag(USART1,USART_FLAG_TC);			//清除USARTx的待处理标志位，清除发送完成标志位
	//**********************************************************//
	
	
	//***** 配置NVIC_USART中断结构体 *****//
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);				//优先级分组   
	
	NVIC_USART_InitStructure.NVIC_IRQChannel = USART1_IRQn;		//可设置USART1/2/3的中断
	NVIC_USART_InitStructure.NVIC_IRQChannelPreemptionPriority = 0;
	NVIC_USART_InitStructure.NVIC_IRQChannelSubPriority = 0;
	NVIC_USART_InitStructure.NVIC_IRQChannelCmd = ENABLE;		//中断使能
	
	NVIC_Init(&NVIC_USART_InitStructure);
	//************************************//
}

void Send32bitData(u32 data)
{
	u8 data_seperated[] = {0, 0, 0, 0};
	u8 i = 0;
	
	data_seperated[0] = data >> 24;
	data_seperated[1] = (data >> 16) & 0xff;
	data_seperated[2] = (data >> 8) & 0xff;
	data_seperated[3] = data & 0xff;
	
	USART_SendData(USART1,0xff);  			
	while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	USART_SendData(USART1,0xff);  			
	while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	
	for(i = 0;i < 4;i++)
	{
		USART_SendData(USART1,data_seperated[i]);  			
		while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	}
}

void Send16bitData(u16 data)
{
	u8 data_seperated[] = {0, 0};
	u8 i = 0;
	
	data_seperated[0] = (data >> 8) & 0xff;
	data_seperated[1] = data & 0xff;
	
	USART_SendData(USART1,0xff);  			
	while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	USART_SendData(USART1,0xff);  			
	while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	
	for(i = 0;i < 2;i++)
	{
		USART_SendData(USART1,data_seperated[i]);  			
		while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	}
}

void Norule_Send16bitData(u16 data)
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

void SFarmOneSegDataSend(u16 data1, u16 data2, u16 data3)
{
	u16 data_group[3];
	u8 data_seperated[] = {0, 0};
	u8 i = 0;
	u8 j = 0;
	
	data_group[0] = data1;
	data_group[1] = data2;
	data_group[2] = data3;
	
	USART_SendData(USART1,0xff);  			
	while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	USART_SendData(USART1,0xff);  			
	while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	
	for(i = 0; i < 3; i++)
	{
		data_seperated[0] = (data_group[i] >> 8) & 0xff;
		data_seperated[1] = data_group[i] & 0xff;	
		for(j = 0; j < 2; j++)
		{
			USART_SendData(USART1,data_seperated[j]);  			
			while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);			
		}
	}
	
}

//串口中断触发函数
void USART1_IRQHandler(void)
{
	USART_ClearFlag(USART1, USART_FLAG_TC);
	if(USART_GetITStatus(USART1, USART_IT_RXNE) != Bit_RESET)
	{
		usart_datareceive[interupt_flag] = USART_ReceiveData(USART1);		
		interupt_flag++;
	}
}


/*void USART1_IRQHandler(void)
{
	u8 merge_data = 0;
	u8 i;
	USART_ClearFlag(USART1, USART_FLAG_TC);
	if(USART_GetITStatus(USART1, USART_IT_RXNE) != Bit_RESET)
	{
		usart_datareceive[interupt_flag] = USART_ReceiveData(USART1);
		
		USART_SendData(USART1,interupt_flag);  			
		while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
		USART_SendData(USART1,merge_data);  			
		while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
		USART_SendData(USART1,usart_datareceive[interupt_flag]);  			
		while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);			
		
		interupt_flag++;
		if(interupt_flag == 2)
		{
			for(i = 0; i <= interupt_flag; i++)
			{
				merge_data += usart_datareceive[i];
			}
			USART_SendData(USART1,merge_data);  			
			while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);		
			interupt_flag = 0;		
		}
	
	}
}*/

/*void SendAllChannalData(u16 data[], u8 ChannalNumber) 
{
	u8 data_seperated[6];
	u8 i = 0;
	
	for(i = 0; i < ChannalNumber; i++)
	{
		data_seperated[2*i] = (data[i] >> 8) & 0xff;
		data_seperated[2*i+1] = data[i] & 0xff;
	}
	
	USART_SendData(USART1,0xff);  			
	while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	USART_SendData(USART1,0xff);  			
	while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	for(i = 0; i < 2*ChannalNumber; i++)
	{
		USART_SendData(USART1,data_seperated[i]);  			
		while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
	}	
}*/


