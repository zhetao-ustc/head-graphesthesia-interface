#include "stm32f10x.h"
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

////这是后来写的程序，所有函数都在这一个文件里面。其他用不上。
//// 指令示例：
//// MOVE 1 3200 5000 + 回车 = 正向转 3200 脉冲，频率5000HZ
//// MOVEFB 0 3200 5000 + 回车 = 正转 3200 脉冲，频率5000HZ
//// MOVEFB 1 3200 5000 + 回车 = 反转 3200 脉冲后，再正转 3200 脉冲
//硬件PWM版本

// 引脚定义
#define ENA_GPIO        GPIOA
#define ENA_PIN         GPIO_Pin_4

#define DIR_GPIO        GPIOA
#define DIR_PIN         GPIO_Pin_6

#define PUL_GPIO        GPIOA
#define PUL_PIN         GPIO_Pin_7  // TIM3_CH2

#define RX_BUF_SIZE     64

char rx_buf[RX_BUF_SIZE];
uint8_t rx_index = 0;

volatile uint32_t target_pulses = 0;
volatile uint32_t current_pulse_count = 0;
volatile uint8_t is_running = 0;
volatile uint8_t enable = 0;
volatile uint8_t direction = 1;

volatile uint8_t movefb_mode = 0;
volatile uint32_t movefb_pulses = 0;
volatile uint8_t movefb_stage = 0;
volatile uint8_t movefb_dir_first = 0;

void GPIO_Config(void) {
    GPIO_InitTypeDef GPIO_InitStructure;
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

    GPIO_InitStructure.GPIO_Pin = ENA_PIN | DIR_PIN;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &GPIO_InitStructure);

    // PA7: TIM3_CH2
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_7;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
    GPIO_Init(GPIOA, &GPIO_InitStructure);

    GPIO_SetBits(ENA_GPIO, ENA_PIN);
    GPIO_ResetBits(DIR_GPIO, DIR_PIN);
}

void USART1_Config(void) {
    GPIO_InitTypeDef GPIO_InitStructure;
    USART_InitTypeDef USART_InitStructure;
    NVIC_InitTypeDef NVIC_InitStructure;

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1 | RCC_APB2Periph_GPIOA, ENABLE);

    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_9;  // TX
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &GPIO_InitStructure);

    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_10; // RX
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IN_FLOATING;
    GPIO_Init(GPIOA, &GPIO_InitStructure);

    USART_InitStructure.USART_BaudRate = 115200;
    USART_InitStructure.USART_WordLength = USART_WordLength_8b;
    USART_InitStructure.USART_StopBits = USART_StopBits_1;
    USART_InitStructure.USART_Parity = USART_Parity_No;
    USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
    USART_InitStructure.USART_Mode = USART_Mode_Rx | USART_Mode_Tx;
    USART_Init(USART1, &USART_InitStructure);

    USART_ITConfig(USART1, USART_IT_RXNE, ENABLE);
    USART_Cmd(USART1, ENABLE);

    NVIC_InitStructure.NVIC_IRQChannel = USART1_IRQn;
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 1;
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&NVIC_InitStructure);
}

void TIM3_PWM_Config(uint32_t freq) {
    uint16_t prescaler = 36-1; // 将定时器时钟设置为 1MHz（72MHz / (71 + 1) = 1MHz）
    uint32_t period;
    TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure;
    NVIC_InitTypeDef NVIC_InitStructure;
    TIM_OCInitTypeDef TIM_OCInitStructure;

    if (freq == 0) freq = 1; // 防止除0

    RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM3, ENABLE);

    period = 2000000 / freq; // 1MHz / 频率 = 周期（单位：微秒）

    TIM_TimeBaseStructure.TIM_Period = period - 1;
    TIM_TimeBaseStructure.TIM_Prescaler = prescaler;
    TIM_TimeBaseStructure.TIM_ClockDivision = TIM_CKD_DIV1;
    TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up;
    TIM_TimeBaseInit(TIM3, &TIM_TimeBaseStructure);

    TIM_OCInitStructure.TIM_OCMode = TIM_OCMode_PWM1;
    TIM_OCInitStructure.TIM_OutputState = TIM_OutputState_Enable;
    TIM_OCInitStructure.TIM_Pulse = period / 2; // 占空比50%
    TIM_OCInitStructure.TIM_OCPolarity = TIM_OCPolarity_High;
    TIM_OC2Init(TIM3, &TIM_OCInitStructure);

    TIM_OC2PreloadConfig(TIM3, ENABLE);
    TIM_ARRPreloadConfig(TIM3, ENABLE);

    NVIC_InitStructure.NVIC_IRQChannel = TIM3_IRQn;
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 0;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 1;
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&NVIC_InitStructure);

    TIM_ITConfig(TIM3, TIM_IT_Update, ENABLE);  // 允许更新中断

    TIM_Cmd(TIM3, DISABLE);
}




void send_str(const char *str) {
    while (*str) {
        USART_SendData(USART1, *str++);
        while (USART_GetFlagStatus(USART1, USART_FLAG_TXE) == RESET);
    }
}

void USART1_IRQHandler(void) {
    if (USART_GetITStatus(USART1, USART_IT_RXNE) != RESET) {
        char c = USART_ReceiveData(USART1);

        if (c == '\r' || c == '\n') {
            rx_buf[rx_index] = 0;
            rx_index = 0;

            if (strncmp(rx_buf, "MOVE ", 5) == 0) {
                uint32_t dir, steps, freq;
                if (sscanf(rx_buf + 5, "%u %u %u", &dir, &steps, &freq) == 3) {
                    direction = dir ? 1 : 0;
                    target_pulses = steps;

                    current_pulse_count = 0;
                    enable = 1;
                    is_running = 1;
                    movefb_mode = 0;

                    TIM3_PWM_Config(freq);


                    TIM_SetCounter(TIM2, 0);

                    TIM_Cmd(TIM3, ENABLE);

                    send_str("MOVE OK\r\n");
                } else {
                    send_str("Invalid MOVE format\r\n");
                }
            } else if (strncmp(rx_buf, "MOVEFB", 6) == 0) {
                uint32_t fb_dir, steps, freq;
                if (sscanf(rx_buf + 6, "%u %u %u", &fb_dir, &steps, &freq) == 3) {
                    movefb_mode = 1;
                    movefb_stage = 0;
                    movefb_dir_first = fb_dir;
                    movefb_pulses = steps;
                    direction = fb_dir ? 0 : 1;
                    target_pulses = steps;

                    current_pulse_count = 0;
                    enable = 1;
                    is_running = 1;

                    TIM3_PWM_Config(freq);


                    TIM_SetCounter(TIM2, 0);

                    TIM_Cmd(TIM3, ENABLE);

                    send_str("MOVEFB Start\r\n");
                } else {
                    send_str("Invalid MOVEFB format\r\n");
                }
            } else if (strncmp(rx_buf, "LOCK", 4) == 0) {
                enable = 1;
                GPIO_ResetBits(ENA_GPIO, ENA_PIN);
                send_str("Locked\r\n");
            } else if (strncmp(rx_buf, "UNLOCK", 6) == 0) {
                enable = 0;
                GPIO_SetBits(ENA_GPIO, ENA_PIN);
                send_str("Unlocked\r\n");
            } else if (strncmp(rx_buf, "STOP", 4) == 0) {
                is_running = 0;
                enable = 0;
                movefb_mode = 0;
                TIM_Cmd(TIM3, DISABLE);
                TIM_Cmd(TIM2, DISABLE);
                GPIO_SetBits(ENA_GPIO, ENA_PIN);
                send_str("Stopped\r\n");
            }
        } else {
            if (rx_index < RX_BUF_SIZE - 1) {
                rx_buf[rx_index++] = c;
            }
        }

        USART_ClearITPendingBit(USART1, USART_IT_RXNE);
    }
}

void TIM3_IRQHandler(void) {
    if (TIM_GetITStatus(TIM3, TIM_IT_Update) != RESET) {
        TIM_ClearITPendingBit(TIM3, TIM_IT_Update);

        current_pulse_count++;
        if (current_pulse_count >= target_pulses) {
            if (movefb_mode && movefb_stage == 0) {
                movefb_stage = 1;
                direction = !direction;
                current_pulse_count = 0;
            } else {
                is_running = 0;
                enable = 0;
                movefb_mode = 0;
                TIM_Cmd(TIM3, DISABLE);
                GPIO_SetBits(ENA_GPIO, ENA_PIN);
                send_str("MOVE Done\r\n");
            }
        }
    }
}

int main(void) {
    SystemInit();
    GPIO_Config();
    USART1_Config();

    SysTick_Config(SystemCoreClock / 1000);  // 1ms 中断

    send_str("Stepper Controller Ready\r\n");

    while (1) {
        if (enable) {
            GPIO_ResetBits(ENA_GPIO, ENA_PIN);
        } else {
            GPIO_SetBits(ENA_GPIO, ENA_PIN);
        }

        GPIO_WriteBit(DIR_GPIO, DIR_PIN, direction ? Bit_SET : Bit_RESET);
    }
}

//GPIO翻转版本
//#include "stm32f10x.h"
//#include <string.h>
//#include <stdlib.h>
//#include <stdio.h>

////这是后来写的程序，所有函数都在这一个文件里面。其他用不上。
//// 指令示例：
//// LOCK + 回车 = 锁定电机
//// UNLOCK + 回车 = 解锁电机
//// MOVE 1 3200 0.1 + 回车 = 正向转 3200 脉冲，每步 0.1ms
//// MOVEFB 0 3200 0.1 + 回车 = 正转 3200 脉冲后，再反转 3200 脉冲
//// MOVEFB 1 3200 0.1 + 回车 = 反转 3200 脉冲后，再正转 3200 脉冲

//#define ENA_GPIO        GPIOA
//#define ENA_PIN         GPIO_Pin_4

//#define DIR_GPIO        GPIOA
//#define DIR_PIN         GPIO_Pin_6

//#define PUL_GPIO        GPIOA
//#define PUL_PIN         GPIO_Pin_7

//#define RX_BUF_SIZE     64

//char rx_buf[RX_BUF_SIZE];
//uint8_t rx_index = 0;

//volatile uint32_t target_pulses = 0;
//volatile uint32_t current_pulse_count = 0;
//volatile uint8_t is_running = 0;
//volatile uint8_t enable = 0;
//volatile uint8_t direction = 1;
//volatile uint32_t speed_us = 10000;

//volatile uint8_t movefb_mode = 0;
//volatile uint32_t movefb_pulses = 0;
//volatile uint8_t movefb_stage = 0;  // 0 表示第一阶段，1 表示第二阶段
//volatile uint8_t movefb_dir_first = 0;

//void GPIO_Config(void) {
//    GPIO_InitTypeDef GPIO_InitStructure;
//    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

//    GPIO_InitStructure.GPIO_Pin = ENA_PIN | DIR_PIN | PUL_PIN;
//    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
//    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
//    GPIO_Init(ENA_GPIO, &GPIO_InitStructure);

//    GPIO_SetBits(ENA_GPIO, ENA_PIN);
//    GPIO_ResetBits(DIR_GPIO, DIR_PIN);
//    GPIO_ResetBits(PUL_GPIO, PUL_PIN);
//}

//void USART1_Config(void) {
//    GPIO_InitTypeDef GPIO_InitStructure;
//    USART_InitTypeDef USART_InitStructure;
//    NVIC_InitTypeDef NVIC_InitStructure;

//    RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1 | RCC_APB2Periph_GPIOA, ENABLE);

//    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_9;
//    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
//    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
//    GPIO_Init(GPIOA, &GPIO_InitStructure);

//    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_10;
//    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IN_FLOATING;
//    GPIO_Init(GPIOA, &GPIO_InitStructure);

//    USART_InitStructure.USART_BaudRate = 115200;
//    USART_InitStructure.USART_WordLength = USART_WordLength_8b;
//    USART_InitStructure.USART_StopBits = USART_StopBits_1;
//    USART_InitStructure.USART_Parity = USART_Parity_No;
//    USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
//    USART_InitStructure.USART_Mode = USART_Mode_Rx | USART_Mode_Tx;
//    USART_Init(USART1, &USART_InitStructure);

//    USART_ITConfig(USART1, USART_IT_RXNE, ENABLE);
//    USART_Cmd(USART1, ENABLE);

//    NVIC_InitStructure.NVIC_IRQChannel = USART1_IRQn;
//    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1;
//    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 1;
//    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
//    NVIC_Init(&NVIC_InitStructure);
//}

//void TIM2_Config(uint32_t pulse_interval_us) {
//    TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure;
//    NVIC_InitTypeDef NVIC_InitStructure;

//    RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM2, ENABLE);

//    TIM_TimeBaseStructure.TIM_Prescaler = 72 - 1;
//    TIM_TimeBaseStructure.TIM_Period = pulse_interval_us - 1;
//    TIM_TimeBaseStructure.TIM_ClockDivision = TIM_CKD_DIV1;
//    TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up;
//    TIM_TimeBaseInit(TIM2, &TIM_TimeBaseStructure);

//    TIM_ITConfig(TIM2, TIM_IT_Update, ENABLE);
//    TIM_Cmd(TIM2, ENABLE);

//    NVIC_InitStructure.NVIC_IRQChannel = TIM2_IRQn;
//    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 0;
//    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 0;
//    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
//    NVIC_Init(&NVIC_InitStructure);
//}

//void send_str(const char *str) {
//    while (*str) {
//        USART_SendData(USART1, *str++);
//        while (USART_GetFlagStatus(USART1, USART_FLAG_TXE) == RESET);
//    }
//}

//void USART1_IRQHandler(void) {
//    if (USART_GetITStatus(USART1, USART_IT_RXNE) != RESET) {
//        char c = USART_ReceiveData(USART1);

//        if (c == '\r' || c == '\n') {
//            rx_buf[rx_index] = 0;
//            rx_index = 0;

//            if (strncmp(rx_buf, "MOVE ", 5) == 0) {
//                uint32_t dir, steps;
//                float interval;
//                if (sscanf(rx_buf + 5, "%u %u %f", &dir, &steps, &interval) == 3) {
//                    direction = dir ? 1 : 0;
//                    target_pulses = steps;
//                    speed_us = (uint32_t)(interval * 1000.0f);
//                    if (speed_us < 100) speed_us = 100;

//                    current_pulse_count = 0;
//                    enable = 1;
//                    is_running = 1;
//                    movefb_mode = 0;
//                    TIM_Cmd(TIM2, DISABLE);
//                    TIM2_Config(speed_us / 2);
//                    send_str("MOVE OK\r\n");
//                } else {
//                    send_str("Invalid MOVE format\r\n");
//                }
//            } else if (strncmp(rx_buf, "MOVEFB", 6) == 0) {
//                uint32_t fb_dir, steps;
//                float interval;
//                if (sscanf(rx_buf + 6, "%u %u %f", &fb_dir, &steps, &interval) == 3) {
//                    movefb_mode = 1;
//                    movefb_stage = 0;
//                    movefb_dir_first = fb_dir;
//                    movefb_pulses = steps;
//                    direction = fb_dir ? 0 : 1;  // 第一个方向
//                    target_pulses = steps;
//                    speed_us = (uint32_t)(interval * 1000.0f);
//                    if (speed_us < 100) speed_us = 100;

//                    current_pulse_count = 0;
//                    enable = 1;
//                    is_running = 1;
//                    TIM_Cmd(TIM2, DISABLE);
//                    TIM2_Config(speed_us / 2);
//                    send_str("MOVEFB Start\r\n");
//                } else {
//                    send_str("Invalid MOVEFB format\r\n");
//                }
//            } else if (strncmp(rx_buf, "LOCK", 4) == 0) {
//                enable = 1;
//                GPIO_ResetBits(ENA_GPIO, ENA_PIN);
//                send_str("Locked\r\n");
//            } else if (strncmp(rx_buf, "UNLOCK", 6) == 0) {
//                enable = 0;
//                GPIO_SetBits(ENA_GPIO, ENA_PIN);
//                send_str("Unlocked\r\n");
//            } else if (strncmp(rx_buf, "STOP", 4) == 0) {
//                is_running = 0;
//                enable = 0;
//                movefb_mode = 0;
//                TIM_Cmd(TIM2, DISABLE);
//                GPIO_SetBits(ENA_GPIO, ENA_PIN);
//                send_str("Stopped\r\n");
//            }
//        } else {
//            if (rx_index < RX_BUF_SIZE - 1) {
//                rx_buf[rx_index++] = c;
//            }
//        }

//        USART_ClearITPendingBit(USART1, USART_IT_RXNE);
//    }
//}

//void TIM2_IRQHandler(void) {
//    if (TIM_GetITStatus(TIM2, TIM_IT_Update) != RESET) {
//        static uint8_t pulse_state = 0;

//        if (enable && is_running) {
//            if (pulse_state == 0) {
//                GPIO_SetBits(PUL_GPIO, PUL_PIN);
//                pulse_state = 1;
//            } else {
//                GPIO_ResetBits(PUL_GPIO, PUL_PIN);
//                pulse_state = 0;
//                current_pulse_count++;

//                if (current_pulse_count >= target_pulses) {
//                    if (movefb_mode && movefb_stage == 0) {
//                        movefb_stage = 1;
//                        direction = movefb_dir_first ? 1 : 0;  // 第二个方向
//                        current_pulse_count = 0;
//                        TIM_Cmd(TIM2, DISABLE);
//                        TIM2_Config(speed_us / 2);
//                        send_str("Reversing...\r\n");
//                    } else {
//                        is_running = 0;
//                        enable = 0;
//                        movefb_mode = 0;
//                        movefb_stage = 0;
//                        GPIO_SetBits(ENA_GPIO, ENA_PIN);
//                        send_str("Done.\r\n");
//                    }
//                }
//            }
//        } else {
//            GPIO_ResetBits(PUL_GPIO, PUL_PIN);
//        }

//        TIM_ClearITPendingBit(TIM2, TIM_IT_Update);
//    }
//}

//int main(void) {
//    SystemInit();
//    GPIO_Config();
//    USART1_Config();
//    TIM2_Config(speed_us / 2);

//    send_str("Stepper Controller Ready\r\n");

//    while (1) {
//        if (enable) {
//            GPIO_ResetBits(ENA_GPIO, ENA_PIN);
//        } else {
//            GPIO_SetBits(ENA_GPIO, ENA_PIN);
//        }

//        GPIO_WriteBit(DIR_GPIO, DIR_PIN, direction ? Bit_SET : Bit_RESET);
//    }
//}
