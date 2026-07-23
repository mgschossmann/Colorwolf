#define _POSIX_C_SOURCE 200112L

#include <stdlib.h>
#include <stdio.h>
#include <libftdi1/ftdi.h>
#include <unistd.h>
#include <string.h>
#include <time.h>
#include <errno.h>


struct transmitterContext {
    struct ftdi_context* ftdi;
    unsigned char buf[513];
};

struct transmitterContext* initInterface(void);
void exitInterface(struct transmitterContext* trC);
int sendData(struct transmitterContext* trC, unsigned char startCode, unsigned char* channels, unsigned numChannels);


struct transmitterContext* initInterface(void)
{
    struct transmitterContext* trC = (struct transmitterContext*)malloc(sizeof(struct transmitterContext));
    if (!trC) {
        fprintf(stderr, "malloc failed\n");
        return NULL;
    }

    memset(trC->buf, 0, 513);
    int rVal;
    trC->ftdi = ftdi_new();

    if (!trC->ftdi) {
        fprintf(stderr, "ftdi_new failed\n");
        free(trC);
        return NULL;
    }

    rVal = ftdi_usb_open(trC->ftdi, 0x0403, 0x6001);
    if (rVal < 0) {
        fprintf(stderr, "ftdi_usb_open failed\n");
        ftdi_free(trC->ftdi);
        free(trC);
        return NULL;
    }

    if (trC->ftdi->type == TYPE_R) {
        unsigned int chipID;
        rVal = ftdi_read_chipid(trC->ftdi, &chipID);
        if (rVal < 0) {
            fprintf(stderr, "ftdi_read_chipid failed\n");
            exitInterface(trC);
            return NULL;
        }
        printf("chipID: %x\n", chipID);
    }

    rVal = ftdi_set_baudrate(trC->ftdi, 250000);
    switch (rVal) {
        case 0: break;
        case -1:
            fprintf(stderr, "ftdi_set_baudrate invalid baudrate\n");
            exitInterface(trC);
            return NULL;
        case -2:
            fprintf(stderr, "ftdi_set_baudrate setting baudrate failed\n");
            exitInterface(trC);
            return NULL;
        case -3:
            fprintf(stderr, "ftdi_set_baudrate USB device unavailable\n");
            exitInterface(trC);
            return NULL;
        default:
            fprintf(stderr, "ftdi_set_baudrate something went wrong\n");
            exitInterface(trC);
            return NULL;
    }

    rVal = ftdi_set_line_property2(trC->ftdi, 8, 2, NONE, BREAK_OFF);
    if (rVal < 0) {
        fprintf(stderr, "ftdi_set_line_property2 failed\n");
        free(trC);
        return NULL;
    }
    return trC;
}


int sendData(struct transmitterContext* trC, unsigned char startCode, unsigned char* channels, unsigned numChannels)
{
    int rVal;
    struct timespec ts1, ts2;

    if (numChannels > 512) {
        return 1;
    }

    static unsigned char bufNull[1] = {0};

    clock_gettime(CLOCK_MONOTONIC, &ts1);

    rVal = ftdi_set_baudrate(trC->ftdi, 125000);
    if(rVal < 0) return rVal;

    rVal = ftdi_write_data(trC->ftdi, bufNull, 1);
    if(rVal < 0) return rVal;
    
    trC->buf[0] = startCode;
    memcpy(trC->buf+1, channels, numChannels);

    rVal = ftdi_set_baudrate(trC->ftdi, 250000);
    if(rVal < 0) return rVal;

    rVal = ftdi_write_data(trC->ftdi, trC->buf, numChannels+1);
    if(rVal < 0) return rVal;

    clock_gettime(CLOCK_MONOTONIC, &ts2);

    // calculate ts1 + 29ms
    ts1.tv_nsec += 29000000;
    if (ts1.tv_nsec >= 1000000000) {
        ts1.tv_nsec -= 1000000000;
        ts1.tv_sec++;
    }

    // calculate ts2 + 7ms
    ts2.tv_nsec += 7000000;
    if (ts2.tv_nsec >= 1000000000) {
        ts2.tv_nsec -= 1000000000;
        ts2.tv_sec++;
    }

    struct timespec* wait_abstime;
    if (ts2.tv_sec > ts1.tv_sec || (ts2.tv_sec == ts1.tv_sec && ts2.tv_nsec > ts1.tv_nsec)) {
        wait_abstime = &ts2;
    } else {
        wait_abstime = &ts1;
    }

    // make sure that send_data is not called again while still busy
    while (clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, wait_abstime, NULL) == EINTR);

    return 0;
}


void exitInterface(struct transmitterContext* trC)
{
    int rVal;
    rVal = ftdi_usb_close(trC->ftdi);
    if (rVal < 0) {
        fprintf(stderr, "ftdi_usb_close failed\n");
        free(trC);
        return;
    }
    ftdi_free(trC->ftdi);
    free(trC);
}
