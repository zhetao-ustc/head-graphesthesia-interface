#include "74HC595.h"

void GPIO74HC595_init(void)
{
	GPIO_InitTypeDef GPIO_InitStruct;
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOF, ENABLE);
	
	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_Out_PP;
	GPIO_InitStruct.GPIO_Pin = SCLR | SCK | RCK | OE | SI;
	GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
	
	GPIO_Init(GPIOF, &GPIO_InitStruct);
}

void SendData74HC595(u8 data)
{
	u8 i;
	
	GPIO_ResetBits(GPIOF, OE);
	GPIO_SetBits(GPIOF, SCLR);
	
	for(i = 0; i < 8; i++)
	{
		if(((data << i) & 0x80) != 0)
			GPIO_SetBits(GPIOF, SI);
		else
			GPIO_ResetBits(GPIOF, SI);
		
		GPIO_ResetBits(GPIOF, SCK);
		delay_us(1);
		GPIO_SetBits(GPIOF, SCK);
	}
	
	GPIO_ResetBits(GPIOF, RCK);
	delay_us(1);
	GPIO_SetBits(GPIOF, RCK);
}
